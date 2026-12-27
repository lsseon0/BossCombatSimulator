# 프로젝트 구조 가이드

이 문서는 재구성된 프로젝트의 폴더 구조를 설명합니다.

---

## 📁 폴더 구조

```
FSMTest/
├── main_menu.py              # 메인 진입점
├── README.md                 # 프로젝트 소개
│
├── src/                      # 소스 코드 (34개 파일)
│   ├── ai/                   # AI 시스템 (8개)
│   │   ├── bt_node.py        # Behavior Tree 노드
│   │   ├── bt_composite.py   # Selector, Sequence
│   │   ├── bt_decorator.py   # Cooldown 등
│   │   ├── bt_leafs.py       # Condition, Action
│   │   ├── hybrid_bt_nodes.py
│   │   ├── blackboard.py     # 공유 데이터
│   │   ├── player_ai.py      # PvE AI
│   │   └── pvp_ai.py         # PvP AI
│   │
│   ├── entities/             # 엔티티 (5개)
│   │   ├── hybrid_monster.py
│   │   ├── soulslike_boss.py
│   │   ├── player_controller.py
│   │   ├── hybrid_fsm.py     # FSM 시스템
│   │   └── soulslike_fsm.py  # 보스 FSM
│   │
│   ├── combat/               # 전투 시스템 (3개)
│   │   ├── damage_calculator.py
│   │   ├── combat_simulator.py
│   │   └── pvp_simulator.py
│   │
│   ├── data/                 # 데이터 로더 (8개)
│   │   ├── stat_loader.py
│   │   ├── stat_factory.py
│   │   ├── equipment_loader.py
│   │   ├── skill_data_loader_v2.py
│   │   ├── skill_fsm_factory_v2.py
│   │   ├── csv_utils.py
│   │   ├── resource_path.py
│   │   └── stat_utils.py
│   │
│   ├── visualization/        # 시각화 (8개)
│   │   ├── soulslike_visualizer.py
│   │   ├── pvp_visualizer.py
│   │   ├── pvp_visualizer_with_ai.py
│   │   ├── boss_visualizer_with_ai.py
│   │   ├── combat_visualizer.py
│   │   ├── pvp_visualizer_stats.py
│   │   ├── ai_window_visualizer.py
│   │   └── shared_state_manager.py
│   │
│   └── utils/                # 유틸리티 (2개)
│       ├── data_driven_builders_v2.py
│       └── ai_decision_visualizer.py
│
├── tools/                    # 밸런싱 도구 (12개)
│   ├── balance_menu.py
│   ├── batch_optimizer.py
│   ├── monte_carlo_balancer.py
│   ├── pvp_balancer.py
│   ├── analyze_balance.py
│   ├── apply_balance_recommendations.py
│   ├── quick_balance_check.py
│   ├── equipment_optimizer.py
│   ├── interactive_dashboard.py
│   ├── character_optimizer_menu.py
│   ├── demo_balance_tools.py
│   └── quick_test_ai_menu.py
│
├── data/                     # CSV 데이터 (5개)
│   ├── character_stats.csv
│   ├── monster_stats.csv
│   ├── items.csv
│   ├── armor_groups.csv
│   └── skills_v2.csv
│
├── docs/                     # 문서 (22개)
│   ├── README.md
│   ├── PROJECT_STRUCTURE.md  (이 파일)
│   ├── RESTRUCTURE_PLAN.md
│   │
│   ├── guides/               # 사용 가이드 (4개)
│   │   ├── EXE_빌드_가이드.md
│   │   ├── 용량최적화_가이드.md
│   │   ├── 실전_활용_가이드.md
│   │   └── OPTIMIZER_README.md
│   │
│   ├── design/               # 설계 문서 (4개)
│   │   ├── BALANCE_DESIGN.md
│   │   ├── BALANCE_TOOLS_README.md
│   │   ├── DESIGN_IMPROVEMENTS.md
│   │   └── BOSS_AI_TREE_EXPLANATION.md
│   │
│   ├── technical/            # 기술 문서 (5개)
│   │   ├── AI_VISUALIZATION_GUIDE.md
│   │   ├── CAMERA_SYSTEM.md
│   │   ├── PERFORMANCE_OPTIMIZATION.md
│   │   ├── SEPARATE_WINDOW_UPDATE.md
│   │   └── SIMULATION_MODE.md
│   │
│   └── updates/              # 업데이트 로그 (3개)
│       ├── MAIN_MENU_AI_UPDATE.md
│       ├── NODE_SIZE_UPDATE.md
│       └── PVP_시각화_수정사항.md
│
├── build_tools/              # 빌드 스크립트 (6개)
│   ├── build_exe.bat
│   ├── build_exe_lite.bat
│   ├── build_lite.bat        (간편 버전)
│   ├── main_menu.spec
│   ├── main_menu_lite.spec
│   └── main_menu_folder.spec
│
├── logs/                     # 로그 파일
├── build/                    # 빌드 임시 파일
├── dist/                     # 빌드 결과물
└── .gitignore                # Git 설정

```

---

## 📦 Import 경로

### 기본 원칙

모든 import는 **프로젝트 루트 기준 절대 경로**를 사용합니다.

### 예시

#### main_menu.py (루트)
```python
from src.ai.player_ai import PlayerAI
from src.entities.soulslike_boss import SoulslikeBoss
from src.data.stat_factory import create_player
from src.visualization.soulslike_visualizer import SoulslikeVisualizer
```

#### src/ai/ 폴더 내 파일 (같은 폴더)
```python
# 같은 폴더 내
from .bt_node import BTNode
from .blackboard import Blackboard

# 다른 폴더
from src.entities.player_controller import Player
```

#### src/visualization/ 폴더 내 파일
```python
from .shared_state_manager import create_shared_visualization_system
from src.ai.player_ai import PlayerAI
from src.entities.soulslike_boss import SoulslikeBoss
```

---

## 🚀 실행 방법

### 개발 환경

```bash
# 루트에서 실행
python main_menu.py
```

### 밸런싱 도구

```bash
# tools 폴더로 이동
cd tools
python balance_menu.py
```

### EXE 빌드

```bash
# build_tools 폴더로 이동
cd build_tools

# 경량 버전 (36MB)
build_lite.bat

# 일반 버전 (65MB)
pyinstaller main_menu.spec
```

---

## 📝 각 폴더 설명

### src/
핵심 게임 로직. 수정 빈도가 높고 재사용성이 중요한 코드.

### tools/
밸런싱 및 최적화 도구. 게임 로직과 독립적으로 실행.

### docs/
모든 문서를 카테고리별로 정리. 가이드, 설계, 기술, 업데이트로 구분.

### build_tools/
빌드 관련 파일만 모음. 소스 코드와 분리.

### data/
게임 데이터 CSV 파일. 변경 빈도가 낮음.

---

## 🔄 파일 추가 가이드

### 새로운 AI 추가
```bash
src/ai/new_ai.py 생성
→ src/ai/__init__.py에 export 추가
```

### 새로운 엔티티 추가
```bash
src/entities/new_entity.py 생성
→ src/entities/__init__.py에 export 추가
```

### 새로운 도구 추가
```bash
tools/new_tool.py 생성
→ tools/ 폴더에서 독립 실행
```

---

## ✅ 장점

### 1. 명확한 구조
- 파일 찾기 쉬움
- 역할 구분 명확
- 신규 개발자 이해 용이

### 2. 확장 가능
- 새 모듈 추가 위치 명확
- 의존성 관리 용이

### 3. 표준 Python 구조
- 포트폴리오로 제시하기 좋음
- 업계 표준 준수

### 4. 유지보수 용이
- 문서와 코드 분리
- 빌드 도구와 소스 분리

---

## 🔧 마이그레이션 완료

- ✅ 64개 Python 파일 카테고리별 분류
- ✅ 22개 문서 카테고리별 정리
- ✅ 17개 테스트 파일 삭제
- ✅ Import 경로 32개 파일 자동 수정
- ✅ 빌드 스크립트 업데이트
- ✅ __init__.py 8개 생성

---

**재구성 완료일**: 2025-11-04
**이전 구조 계획서**: `docs/RESTRUCTURE_PLAN.md`
