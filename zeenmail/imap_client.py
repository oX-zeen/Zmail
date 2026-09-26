from __future__ import annotations

import email
import imaplib
import mimetypes
import re
import socket
import ssl
import threading
from datetime import datetime
from email import policy
from email.header import decode_header, make_header
from email.parser import BytesParser
from email.utils import parsedate_to_datetime
from typing import Callable, TypeVar

from .models import Account, MessageAttachment, MessageDetail, MessageHeader, SearchQuery


T = TypeVar("T")
_UID_RE = re.compile(rb"\bUID\s+(\d+)", re.I)
_SIZE_RE = re.compile(rb"\bRFC822\.SIZE\s+(\d+)", re.I)
_FLAGS_RE = re.compile(rb"\bFLAGS\s+\(([^)]*)\)", re.I)


class MailError(RuntimeError):
    pass


def _decoded(value: object, fallback: str = "") -> str:
    if value is None:
        return fallback
    try:
        return str(make_header(decode_header(str(value)))).strip() or fallback
    except Exception:
        return str(value).strip() or fallback


def _date(value: object) -> str:
    if not value:
        return ""
    try:
        parsed = parsedate_to_datetime(str(value))
        return parsed.astimezone().strftime("%Y-%m-%d  %H:%M")
    except Exception:
        return str(value)[:32]


def _body_part(message: email.message.Message, kind: str) -> str:
    if message.is_multipart():
        candidates = message.walk()
    else:
        candidates = (message,)
    for part in candidates:
        if part.get_content_type() != kind:
            continue
        if "attachment" in str(part.get("Content-Disposition", "")).lower():
            continue
        try:
            content = part.get_content()
            if isinstance(content, str):
                return content.replace("\x00", "")
        except Exception:
            payload = part.get_payload(decode=True) or b""
            charset = part.get_content_charset() or "utf-8"
            return payload.decode(charset, errors="replace").replace("\x00", "")
    return ""


def _attachments(message: email.message.Message) -> tuple[MessageAttachment, ...]:
    result: list[MessageAttachment] = []
    for index, part in enumerate(message.walk(), 1):
        if part.is_multipart():
            continue
        disposition = part.get_content_disposition() or ""
        filename = _decoded(part.get_filename())
        content_id = str(part.get("Content-ID", "")).strip().strip("<>")
        inline = disposition == "inline" or bool(content_id)
        if disposition != "attachment" and not filename and not inline:
            continue
        payload = part.get_payload(decode=True) or b""
        if not payload:
            continue
        content_type = part.get_content_type() or "application/octet-stream"
        if not filename:
            extension = mimetypes.guess_extension(content_type) or ""
            filename = f"inline-{index}{extension}"
        result.append(MessageAttachment(
            filename=filename,
            content_type=content_type,
            size=len(payload),
            data=payload,
            content_id=content_id,
            inline=inline,
        ))
    return tuple(result)


def build_search_criteria(query: SearchQuery) -> tuple[object, ...]:
    """Build bounded IMAP SEARCH arguments without interpolating raw commands."""
    criteria: list[bytes] = []

    def add_text(field: str, value: str) -> None:
        value = value.strip()
        if not value:
            return
        encoded = value.replace("\\", "\\\\").replace('"', '\\"').encode("utf-8")
        criteria.extend((field.encode("ascii"), b'"' + encoded + b'"'))

    def add_date(field: str, value: str) -> None:
        value = value.strip()
        if not value:
            return
        try:
            parsed = datetime.strptime(value, "%Y-%m-%d")
        except ValueError as exc:
            raise MailError("صيغة التاريخ يجب أن تكون YYYY-MM-DD.") from exc
        criteria.extend((field.encode("ascii"), parsed.strftime("%d-%b-%Y").encode("ascii")))

    add_text("TEXT", query.text)
    add_text("FROM", query.sender)
    add_text("SUBJECT", query.subject)
    add_date("SINCE", query.since)
    add_date("BEFORE", query.before)
    if query.unread_only:
        criteria.append(b"UNSEEN")
    return tuple(criteria or [b"ALL"])


class FastImapClient:
    """One connection, bounded retries, batched header reads."""

    HEADER_FIELDS = "SUBJECT FROM TO DATE MESSAGE-ID"

    def __init__(self, timeout: int = 15) -> None:
        self.timeout = max(5, int(timeout))
        self._mailbox: imaplib.IMAP4_SSL | None = None
        self._account: Account | None = None
        self._folder = ""
        self._lock = threading.RLock()

    @property
    def account(self) -> Account | None:
        return self._account

    def disconnect(self) -> None:
        with self._lock:
            mailbox, self._mailbox = self._mailbox, None
            self._folder = ""
            if mailbox:
                try:
                    mailbox.logout()
                except Exception:
                    try:
                        mailbox.shutdown()
                    except Exception:
                        pass

    def connect(self, account: Account) -> str:
        servers = account.server_candidates
        if not servers:
            raise MailError("تعذر اكتشاف خادم IMAP. أدخل الخادم يدويًا من تعديل الحساب.")
        with self._lock:
            self.disconnect()
            last_network_error: BaseException | None = None
            for server in servers:
                mailbox: imaplib.IMAP4_SSL | None = None
                try:
                    context = ssl.create_default_context()
                    mailbox = imaplib.IMAP4_SSL(
                        server, account.port, ssl_context=context, timeout=self.timeout
                    )
                    mailbox.login(account.email, account.password)
                except imaplib.IMAP4.error as exc:
                    if mailbox:
                        try:
                            mailbox.shutdown()
                        except Exception:
                            pass
                    # Do not send the same password to another host after an
                    # authentication response; this avoids unnecessary lockouts.
                    raise MailError("فشل تسجيل الدخول. تحقق من البريد وكلمة مرور التطبيق.") from exc
                except (OSError, socket.timeout, ssl.SSLError) as exc:
                    last_network_error = exc
                    if mailbox:
                        try:
                            mailbox.shutdown()
                        except Exception:
                            pass
                    continue
                self._mailbox = mailbox
                self._account = account
                return server
            attempted = "، ".join(servers)
            raise MailError(f"تعذر الاتصال بخادم IMAP ({attempted}): {last_network_error}")

    def _reconnect(self) -> None:
        if not self._account:
            raise MailError("لا يوجد حساب متصل.")
        account = self._account
        self.connect(account)

    def _run(self, action: Callable[[], T]) -> T:
        with self._lock:
            if not self._mailbox:
                raise MailError("لا يوجد حساب متصل.")
            try:
                return action()
            except (imaplib.IMAP4.abort, OSError, socket.timeout, ssl.SSLError):
                self._reconnect()
                return action()

    @staticmethod
    def _ok(status: str, message: str) -> None:
        if status != "OK":
            raise MailError(message)

    def _select(self, folder: str) -> int:
        assert self._mailbox
        if self._folder == folder:
            return 0
        status, data = self._mailbox.select(folder, readonly=True)
        self._ok(status, f"تعذر فتح المجلد: {folder}")
        self._folder = folder
        try:
            return int(data[0])
        except Exception:
            return 0

    def folders(self) -> list[str]:
        def work() -> list[str]:
            assert self._mailbox
            status, rows = self._mailbox.list()
            self._ok(status, "تعذر تحميل المجلدات.")
            result = ["INBOX"]
            for raw in rows or []:
                if not isinstance(raw, bytes):
                    continue
                text = raw.decode("utf-8", errors="replace")
                match = re.search(r'(?:"([^"]+)"|([^\s]+))$', text)
                name = (match.group(1) or match.group(2)) if match else ""
                if name and name not in result:
                    result.append(name)
            return result
        return self._run(work)

    def fetch_headers_page(
        self, folder: str, offset: int, page_size: int
    ) -> tuple[list[MessageHeader], int, bool]:
        """One SEARCH plus one FETCH per 50 headers; never downloads bodies."""
        def work() -> tuple[list[MessageHeader], int, bool]:
            assert self._mailbox
            self._select(folder)
            status, data = self._mailbox.uid("search", None, "ALL")
            self._ok(status, "تعذر البحث عن الرسائل.")
            all_uids = (data[0] or b"").split()
            all_uids.reverse()
            total = len(all_uids)
            selected = all_uids[offset: offset + page_size]
            if not selected:
                return [], total, False

            ordered = self._fetch_headers_for_uids(selected)
            return ordered, total, offset + len(selected) < total
        return self._run(work)

    def _fetch_headers_for_uids(self, selected: list[bytes]) -> list[MessageHeader]:
        assert self._mailbox
        parsed: dict[str, MessageHeader] = {}
        for start in range(0, len(selected), 50):
            chunk = selected[start:start + 50]
            uid_set = b",".join(chunk).decode("ascii")
            parts = f"(UID FLAGS RFC822.SIZE BODY.PEEK[HEADER.FIELDS ({self.HEADER_FIELDS})])"
            status, rows = self._mailbox.uid("fetch", uid_set, parts)
            self._ok(status, "تعذر تحميل عناوين الرسائل.")
            for row in rows or []:
                if not (isinstance(row, tuple) and len(row) >= 2):
                    continue
                meta, header_bytes = row[0], row[1]
                if not isinstance(meta, bytes) or not isinstance(header_bytes, bytes):
                    continue
                uid_match = _UID_RE.search(meta)
                if not uid_match:
                    continue
                uid = uid_match.group(1).decode("ascii")
                size_match = _SIZE_RE.search(meta)
                flags_match = _FLAGS_RE.search(meta)
                flags = flags_match.group(1).split() if flags_match else []
                msg = BytesParser(policy=policy.default).parsebytes(header_bytes)
                parsed[uid] = MessageHeader(
                    uid=uid,
                    subject=_decoded(msg.get("Subject"), "(No subject)"),
                    sender=_decoded(msg.get("From")),
                    date=_date(msg.get("Date")),
                    size=int(size_match.group(1)) if size_match else 0,
                    seen=b"\\Seen" in flags,
                )
        return [parsed[uid.decode("ascii")] for uid in selected if uid.decode("ascii") in parsed]

    def search_headers(
        self, folder: str, query: SearchQuery, offset: int, page_size: int
    ) -> tuple[list[MessageHeader], int, bool]:
        def work() -> tuple[list[MessageHeader], int, bool]:
            assert self._mailbox
            self._select(folder)
            criteria = build_search_criteria(query)
            uses_utf8 = any(any(byte > 127 for byte in item) for item in criteria if isinstance(item, bytes))
            charset: str | None = "UTF-8" if uses_utf8 else None
            status, data = self._mailbox.uid("search", charset, *criteria)
            self._ok(status, "تعذر تنفيذ البحث على الخادم.")
            all_uids = (data[0] or b"").split()
            all_uids.reverse()
            total = len(all_uids)
            selected = all_uids[offset: offset + page_size]
            headers = self._fetch_headers_for_uids(selected) if selected else []
            return headers, total, offset + len(selected) < total
        return self._run(work)

    def fetch_message(self, folder: str, uid: str, mark_seen: bool = False) -> MessageDetail:
        def work() -> MessageDetail:
            assert self._mailbox
            self._select(folder)
            status, rows = self._mailbox.uid("fetch", uid, "(UID RFC822.SIZE BODY.PEEK[])")
            self._ok(status, "تعذر تحميل الرسالة.")
            raw = b""
            size = 0
            for row in rows or []:
                if isinstance(row, tuple) and len(row) >= 2 and isinstance(row[1], bytes):
                    raw = row[1]
                    meta = row[0] if isinstance(row[0], bytes) else b""
                    size_match = _SIZE_RE.search(meta)
                    size = int(size_match.group(1)) if size_match else len(raw)
                    break
            if not raw:
                raise MailError("لم تعد الرسالة موجودة على الخادم.")
            if mark_seen:
                self._mailbox.uid("store", uid, "+FLAGS.SILENT", "(\\Seen)")
            msg = BytesParser(policy=policy.default).parsebytes(raw)
            return MessageDetail(
                uid=uid,
                subject=_decoded(msg.get("Subject"), "(No subject)"),
                sender=_decoded(msg.get("From")),
                recipients=_decoded(msg.get("To")),
                date=_date(msg.get("Date")),
                text=_body_part(msg, "text/plain"),
                html=_body_part(msg, "text/html"),
                raw_size=size,
                attachments=_attachments(msg),
            )
        return self._run(work)
