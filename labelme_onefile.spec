# -*- mode: python ; coding: utf-8 -*-
from importlib import metadata
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files
from PyInstaller.utils.hooks import collect_submodules
from PyInstaller.utils.hooks import copy_metadata

# Paths are relative to this spec file, so the repo can be cloned anywhere.
ROOT = Path(SPECPATH).resolve()
SRC = str(ROOT / "labelme-main")
LEGACY = SRC + "/labelme/_legacy_data"

# Only .labelmerc stays embedded. labels.txt / flags.txt / label-flags.json
# are loaded from the folder containing labelme.exe so they stay editable.
datas = [
    item for item in collect_data_files("labelme")
    if "_legacy_data" not in item[0]
]
datas += [
    (LEGACY + "/.labelmerc", "labelme/_legacy_data"),
]
# osam loads model config/tokenizer files at import time.
datas += collect_data_files("osam")
hiddenimports = collect_submodules("labelme") + collect_submodules("osam")

# labelme, osam, gdown and friends all read versions/dist metadata at import
# time. A frozen build must ship every .dist-info or importlib.metadata.version()
# raises PackageNotFoundError (which in turn breaks osam.Client import).
for dist in metadata.distributions():
    name = dist.metadata.get("Name")
    if not name:
        continue
    try:
        datas += copy_metadata(name)
    except Exception:
        pass

a = Analysis(
    [str(ROOT / "labelme_entry.py")],
    pathex=[SRC],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="labelme",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
