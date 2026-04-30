# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['D:\\Practice\\COAL Project Simulator\\gui.py'],
    pathex=[],
    binaries=[],
    datas=[('D:\\Practice\\COAL Project Simulator\\examples\\addressing_modes.asm', 'examples'), ('D:\\Practice\\COAL Project Simulator\\examples\\arithmetic_demo.asm', 'examples'), ('D:\\Practice\\COAL Project Simulator\\examples\\fibonacci.asm', 'examples'), ('D:\\Practice\\COAL Project Simulator\\examples\\mano_style.asm', 'examples'), ('D:\\Practice\\COAL Project Simulator\\examples\\subroutine.asm', 'examples')],
    hiddenimports=[],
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
    a.binaries,
    a.datas,
    [],
    name='16bit_Processor_Simulator',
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
