# -*- mode: python ; coding: utf-8 -*-

"""
PyInstaller spec file for Soulslike Combat Simulator (폴더 배포 버전)
단일 파일 대신 폴더로 배포 - 압축이 더 잘되고 로딩 속도가 빠름
"""

block_cipher = None

a = Analysis(
    ['main_menu.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('data/character_stats.csv', 'data'),
        ('data/monster_stats.csv', 'data'),
        ('data/items.csv', 'data'),
        ('data/armor_groups.csv', 'data'),
        ('data/skills_v2.csv', 'data'),
        ('data/skill_groups.csv', 'data'),
    ],
    hiddenimports=[
        'matplotlib.backends.backend_agg',
        'numpy',
        'bt_node',
        'bt_composite',
        'bt_decorator',
        'bt_leafs',
        'hybrid_fsm',
        'soulslike_fsm',
        'hybrid_monster',
        'soulslike_boss',
        'player_controller',
        'player_ai',
        'pvp_ai',
        'stat_loader',
        'stat_factory',
        'equipment_loader',
        'combat_simulator',
        'pvp_simulator',
        'soulslike_visualizer',
        'pvp_visualizer',
        'pvp_visualizer_with_ai',
        'boss_visualizer_with_ai',
        'ai_window_visualizer',
        'shared_state_manager',
        'combat_visualizer',
        'pvp_visualizer_stats',
        'blackboard',
        'damage_calculator',
        'stat_utils',
        'csv_utils',
        'resource_path',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'pandas',
        'tkinter',
        'tk',
        'tcl',
        '_tkinter',
        'pytest',
        'unittest',
        'test',
        'py',
        'pygments',
        'matplotlib.backends.backend_qt5agg',
        'matplotlib.backends.backend_gtk3',
        'matplotlib.backends.backend_wx',
        'matplotlib.backends.backend_tkagg',
        'sympy',
        'scipy',
        'setuptools',
        'distutils',
        'wheel',
        'sphinx',
        'docutils',
        'lxml',
        'html5lib',
        'openpyxl',
        'IPython',
        'jupyter',
        'notebook',
        'jinja2',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# 폴더 형태 배포를 위해 EXE와 COLLECT 분리
exe = EXE(
    pyz,
    a.scripts,
    [],  # 빈 리스트 - 바이너리 분리
    exclude_binaries=True,  # 바이너리를 폴더에 분리
    name='SoulslikeCombatSimulator',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)

# 모든 파일을 폴더로 수집
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='SoulslikeCombatSimulator',
)
