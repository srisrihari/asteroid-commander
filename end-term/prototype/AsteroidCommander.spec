# PyInstaller spec for Asteroid Commander.
# Build with:   pyinstaller AsteroidCommander.spec
# Output:       dist/AsteroidCommander/AsteroidCommander (Linux/macOS)
#               dist/AsteroidCommander/AsteroidCommander.exe (Windows)

# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=[],
    datas=[],
    hiddenimports=[
        'asteroid_commander',
        'asteroid_commander.game',
        'asteroid_commander.player',
        'asteroid_commander.asteroid',
        'asteroid_commander.bullet',
        'asteroid_commander.starfield',
        'asteroid_commander.settings',
        'asteroid_commander.utils',
        'asteroid_commander.powerup',
        'asteroid_commander.ufo',
        'asteroid_commander.particles',
        'asteroid_commander.shake',
        'asteroid_commander.sfx',
        'asteroid_commander.highscore',
        'asteroid_commander.boss',
        'asteroid_commander.achievements',
        'asteroid_commander.popups',
        'asteroid_commander.music',
        'asteroid_commander.draw_fx',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    # pkg_resources (used by pygame's runtime hook) needs `email` at import
    # time, so keep it in the bundle. Tkinter and the test stack are still safe
    # to drop.
    excludes=['tkinter', 'unittest'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='AsteroidCommander',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,       # hide console on Windows; game is windowed
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='AsteroidCommander',
)
