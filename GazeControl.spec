# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec for building GazeControl Windows executable.
# Adjust the mediapipe path in datas to match your environment.

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[],  # Add mediapipe modules path if needed for your build
    hiddenimports=['win32api', 'pyttsx3.drivers', 'pyttsx3.drivers.sapi5'],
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
    name='GazeControl',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='GazeControl',
)
