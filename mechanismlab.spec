# -*- mode: python ; coding: utf-8 -*-
"""Windowed MechanismLab build. Data and exports stay beside the executable."""

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

datas = [("mechanismlab/resources", "mechanismlab/resources")]
datas += collect_data_files("matplotlib")

a = Analysis(
    ["run.py"],
    pathex=["."],
    binaries=[],
    datas=datas,
    hiddenimports=collect_submodules("mechanismlab"),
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
    [],
    exclude_binaries=True,
    name="MechanismLab",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="MechanismLab",
)
