# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['weather_tray_app.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('weather_icons_dovora_interactive\\PNG\\128\\*.png', 'weather_icons_dovora_interactive\\PNG\\128'),
    ],
    hiddenimports=['pystray._win32', 'PIL'],
    hookspath=[],
    hooksconfig={},
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='WeatherTrayApp',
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
    icon=None,
)
