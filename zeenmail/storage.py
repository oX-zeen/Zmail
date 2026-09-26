from __future__ import annotations

import base64
import ctypes
import json
import os
import tempfile
from ctypes import wintypes
from pathlib import Path
from typing import Any

from .models import Account


APP_DIR = Path.home() / ".zmail"
ACCOUNTS_FILE = APP_DIR / "accounts.json"
SETTINGS_FILE = APP_DIR / "settings.json"
LEGACY_ACCOUNTS_FILE = Path.home() / ".pro_mail_manager_ultra" / "accounts.json"


class StorageError(RuntimeError):
    pass


class _DataBlob(ctypes.Structure):
    _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_byte))]


class SecretProtector:
    """Windows DPAPI protection tied to the current Windows user."""

    PREFIX = "dpapi:"
    CRYPTPROTECT_UI_FORBIDDEN = 0x1

    def __init__(self) -> None:
        if os.name != "nt":
            raise StorageError("Zeen Mail Manager requires Windows for secure credential storage.")
        self.crypt32 = ctypes.WinDLL("crypt32", use_last_error=True)
        self.kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        self.crypt32.CryptProtectData.argtypes = [
            ctypes.POINTER(_DataBlob), wintypes.LPCWSTR, ctypes.POINTER(_DataBlob),
            ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(_DataBlob),
        ]
        self.crypt32.CryptProtectData.restype = wintypes.BOOL
        self.crypt32.CryptUnprotectData.argtypes = [
            ctypes.POINTER(_DataBlob), ctypes.POINTER(wintypes.LPWSTR), ctypes.POINTER(_DataBlob),
            ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(_DataBlob),
        ]
        self.crypt32.CryptUnprotectData.restype = wintypes.BOOL
        self.kernel32.LocalFree.argtypes = [ctypes.c_void_p]

    @staticmethod
    def _blob(data: bytes) -> tuple[_DataBlob, Any]:
        buf = ctypes.create_string_buffer(data)
        return _DataBlob(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_byte))), buf

    def protect(self, value: str) -> str:
        raw, keepalive = self._blob(value.encode("utf-8"))
        out = _DataBlob()
        if not self.crypt32.CryptProtectData(
            ctypes.byref(raw), "Zmail", None, None, None,
            self.CRYPTPROTECT_UI_FORBIDDEN, ctypes.byref(out),
        ):
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            encrypted = ctypes.string_at(out.pbData, out.cbData)
            return self.PREFIX + base64.b64encode(encrypted).decode("ascii")
        finally:
            self.kernel32.LocalFree(out.pbData)

    def unprotect(self, value: str) -> tuple[str, bool]:
        if not value.startswith(self.PREFIX):
            return value, True
        encrypted = base64.b64decode(value[len(self.PREFIX):], validate=True)
        raw, keepalive = self._blob(encrypted)
        out = _DataBlob()
        description = wintypes.LPWSTR()
        if not self.crypt32.CryptUnprotectData(
            ctypes.byref(raw), ctypes.byref(description), None, None, None,
            self.CRYPTPROTECT_UI_FORBIDDEN, ctypes.byref(out),
        ):
            raise StorageError("تعذر فك كلمة المرور لهذا المستخدم في Windows.")
        try:
            return ctypes.string_at(out.pbData, out.cbData).decode("utf-8"), False
        finally:
            self.kernel32.LocalFree(out.pbData)
            if description:
                self.kernel32.LocalFree(description)


def _atomic_write(path: Path, payload: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=path.name, suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


class AccountStore:
    def __init__(self, path: Path = ACCOUNTS_FILE, legacy_path: Path | None = LEGACY_ACCOUNTS_FILE) -> None:
        self.path = path
        self.legacy_path = legacy_path
        self.protector = SecretProtector()

    def load(self) -> tuple[list[Account], bool]:
        source = self.path
        imported_legacy = False
        if not source.exists() and self.legacy_path and self.legacy_path.exists():
            source = self.legacy_path
            imported_legacy = True
        if not source.exists():
            return [], False
        try:
            raw = json.loads(source.read_text(encoding="utf-8"))
            accounts: list[Account] = []
            migrated = False
            for item in raw if isinstance(raw, list) else []:
                password, was_plaintext = self.protector.unprotect(str(item.get("password", "")))
                migrated |= was_plaintext
                accounts.append(Account.from_dict(item, password))
            return accounts, migrated or imported_legacy
        except Exception as exc:
            raise StorageError(f"تعذر قراءة ملف الحسابات: {exc}") from exc

    def save(self, accounts: list[Account]) -> None:
        rows = []
        for account in accounts:
            rows.append({
                "id": account.id,
                "name": account.name,
                "email": account.email,
                "password": self.protector.protect(account.password),
                "imap_server": account.imap_server,
                "port": account.port,
                "folder": account.folder,
                "last_sync": account.last_sync,
            })
        _atomic_write(self.path, json.dumps(rows, ensure_ascii=False, indent=2))


DEFAULT_SETTINGS = {
    "theme": "dark",
    "language": "en",
    "window_geometry": "1440x860",
    "page_size": 50,
    "timeout": 15,
    "mark_seen": False,
}


class SettingsStore:
    def __init__(self, path: Path = SETTINGS_FILE) -> None:
        self.path = path

    def load(self) -> dict[str, Any]:
        result = DEFAULT_SETTINGS.copy()
        if self.path.exists():
            try:
                data = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    result.update(data)
            except Exception:
                pass
        return result

    def save(self, settings: dict[str, Any]) -> None:
        _atomic_write(self.path, json.dumps(settings, ensure_ascii=False, indent=2))
