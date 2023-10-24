# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_data_files

tool_srt_datas = [('assets/bins', 'assets/bins'), ('assets/images', 'assets/images')]
tool_srt_datas += collect_data_files('faster_whisper')

tool_video_datas = [('assets/bins', 'assets/bins')]


block_cipher = None

tool_srt_a = Analysis(
    ['tool_srt.py'],
    pathex=[],
    binaries=[],
    datas=tool_srt_datas,
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)
tool_srt_pyz = PYZ(tool_srt_a.pure, tool_srt_a.zipped_data, cipher=block_cipher)

tool_srt_exe = EXE(
    tool_srt_pyz,
    tool_srt_a.scripts,
    [],
    exclude_binaries=True,
    name='tool_srt',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

tool_video_a = Analysis(
    ['tool_video.py'],
    pathex=[],
    binaries=[],
    datas=tool_video_datas,
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)
tool_video_pyz = PYZ(tool_video_a.pure, tool_video_a.zipped_data, cipher=block_cipher)

tool_video_exe = EXE(
    tool_video_pyz,
    tool_video_a.scripts,
    [],
    exclude_binaries=True,
    name='tool_video',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(tool_srt_exe,
               tool_srt_a.binaries,
               tool_srt_a.zipfiles,
               tool_srt_a.datas,
               tool_video_exe,
               tool_video_a.binaries,
               tool_video_a.zipfiles,
               tool_video_a.datas,
			   strip=False,
			   upx=True,
			   upx_exclude=[],
               name='tool')
