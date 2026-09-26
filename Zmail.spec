# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path
from PyInstaller.utils.hooks import collect_all, collect_data_files

root = Path(SPECPATH)
tkinterweb_datas, tkinterweb_binaries, tkinterweb_hiddenimports = collect_all("tkinterweb")

a = Analysis(
    [str(root / "main.py")],
    pathex=[str(root)],
    binaries=tkinterweb_binaries,
    datas=collect_data_files("customtkinter") + tkinterweb_datas,
    hiddenimports=tkinterweb_hiddenimports,
    hookspath=[],
    runtime_hooks=[],
    excludes=[
        "cryptography", "keyring", "pytest", "numpy",
        "matplotlib", "email.tests", "unittest",
    ],
    noarchive=False,
    optimize=1,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="Zmail",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    version=str(root / "version_info.txt"),
    icon="NONE",
    disable_windowed_traceback=False,
)
