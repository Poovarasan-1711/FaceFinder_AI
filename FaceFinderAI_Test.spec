# -*- mode: python ; coding: utf-8 -*-

from PyInstaller.utils.hooks import collect_all, collect_data_files

datas = [
    (
        r"C:\Users\ADMIN\.insightface\models",
        "insightface/models"
    ),
    (
        r"D:\FaceFinder_v2\venv\Lib\site-packages\insightface\data\objects",
        "objects"
    ),
]

binaries = []
hiddenimports = []

# Collect InsightFace
d, b, h = collect_all("insightface")
datas += d
binaries += b
hiddenimports += h

# Collect ONNX Runtime
d, b, h = collect_all("onnxruntime")
datas += d
binaries += b
hiddenimports += h

# Collect all InsightFace data
datas += collect_data_files("insightface", include_py_files=True)

# Project folders
datas += [
    ("assets", "assets"),
    ("known_faces", "known_faces"),
    ("results", "results"),
]
datas += [
    (
        r"C:\Users\ADMIN\.insightface\models",
        "insightface\models"
    ),
]

a = Analysis(
    ["gui.py"],
    pathex=["."],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="FaceFinderAI_Test",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="FaceFinderAI_Test",
)