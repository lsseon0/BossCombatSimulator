# -*- mode: python ; coding: utf-8 -*-

"""
PyInstaller spec file for Soulslike Combat Simulator (경량 버전)
불필요한 라이브러리를 제외하여 용량을 대폭 줄인 버전입니다.
"""

block_cipher = None

a = Analysis(
    ['../main_menu.py'],
    pathex=['..'],
    binaries=[],
    datas=[
        # CSV 데이터 파일 포함
        ('../data/character_stats.csv', 'data'),
        ('../data/monster_stats.csv', 'data'),
        ('../data/items.csv', 'data'),
        ('../data/armor_groups.csv', 'data'),
        ('../data/skills_v2.csv', 'data'),
        ('../data/skill_groups.csv', 'data'),
    ],
    hiddenimports=[
        # matplotlib 최소 백엔드만 포함
        'matplotlib.backends.backend_agg',
        # numpy만 포함 (pandas 제외)
        'numpy',
        # 프로젝트 모듈들 (새 구조)
        'src.ai.bt_node',
        'src.ai.bt_composite',
        'src.ai.bt_decorator',
        'src.ai.bt_leafs',
        'src.ai.hybrid_bt_nodes',
        'src.ai.blackboard',
        'src.ai.player_ai',
        'src.ai.pvp_ai',
        'src.entities.hybrid_fsm',
        'src.entities.soulslike_fsm',
        'src.entities.hybrid_monster',
        'src.entities.soulslike_boss',
        'src.entities.player_controller',
        'src.data.stat_loader',
        'src.data.stat_factory',
        'src.data.equipment_loader',
        'src.data.stat_utils',
        'src.data.csv_utils',
        'src.data.resource_path',
        'src.combat.combat_simulator',
        'src.combat.pvp_simulator',
        'src.combat.damage_calculator',
        'src.visualization.soulslike_visualizer',
        'src.visualization.pvp_visualizer',
        'src.visualization.pvp_visualizer_with_ai',
        'src.visualization.boss_visualizer_with_ai',
        'src.visualization.ai_window_visualizer',
        'src.visualization.shared_state_manager',
        'src.visualization.combat_visualizer',
        'src.visualization.pvp_visualizer_stats',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # 대용량 불필요 라이브러리 제외
        'pandas',  # 30MB 절약
        'tkinter',  # 10MB 절약
        'tk',
        'tcl',
        '_tkinter',
        # 테스트/개발 도구 제외
        'pytest',
        'unittest',
        'test',
        'py',
        'pygments',
        # 사용하지 않는 matplotlib 백엔드
        'matplotlib.backends.backend_qt5agg',
        'matplotlib.backends.backend_gtk3',
        'matplotlib.backends.backend_wx',
        'matplotlib.backends.backend_tkagg',  # tkinter 의존
        # 수학/과학 라이브러리 (사용 안 함)
        'sympy',
        'scipy',
        # 불필요한 setuptools 모듈
        'setuptools',
        'distutils',
        'wheel',
        # 문서 관련
        'sphinx',
        'docutils',
        # XML/HTML 파싱 (사용 안 함)
        'lxml',
        'html5lib',
        'openpyxl',  # 엑셀 (사용 안 함)
        # 기타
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

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='SoulslikeCombatSimulator_Lite',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,  # UPX 압축 활성화
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)
