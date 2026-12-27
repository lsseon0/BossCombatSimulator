# -*- mode: python ; coding: utf-8 -*-

"""
PyInstaller spec file for Soulslike Combat Simulator
이 파일로 main_menu.py를 독립 실행 .exe로 패키징합니다.
"""

block_cipher = None

a = Analysis(
    ['main_menu.py'],
    pathex=[],
    binaries=[],
    datas=[
        # CSV 데이터 파일 포함 (필수!)
        ('data/character_stats.csv', 'data'),
        ('data/monster_stats.csv', 'data'),
        ('data/items.csv', 'data'),
        ('data/armor_groups.csv', 'data'),
        ('data/skills_v2.csv', 'data'),
        ('data/skill_groups.csv', 'data'),
    ],
    hiddenimports=[
        # matplotlib 백엔드
        'matplotlib.backends.backend_tkagg',
        'matplotlib.backends.backend_agg',
        # numpy/pandas
        'numpy',
        'pandas',
        # 프로젝트 모듈들 (명시적으로 포함)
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
        # 불필요한 모듈 제외 (용량 줄이기)
        'tkinter.test',
        'unittest',
        'test',
    ],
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
    name='SoulslikeCombatSimulator',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,  # 압축 활성화 (용량 감소)
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,  # 콘솔 창 표시 (메뉴 입력을 위해 필요)
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # 아이콘 파일이 있다면 경로 지정: 'icon.ico'
)
