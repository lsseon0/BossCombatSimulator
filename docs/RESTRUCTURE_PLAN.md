# 프로젝트 구조 재정리 계획

## 현재 문제점
- 64개 Python 파일이 루트에 모두 있음
- 22개 문서 파일이 루트에 혼재
- 빌드 스크립트와 소스 코드가 섞임
- 카테고리 구분 없어 파일 찾기 어려움

---

## 새로운 구조

```
FSMTest/
├── main_menu.py              # 메인 진입점 (루트 유지)
│
├── src/                      # 소스 코드
│   ├── __init__.py
│   │
│   ├── ai/                   # AI 시스템 (8개)
│   │   ├── __init__.py
│   │   ├── bt_node.py
│   │   ├── bt_composite.py
│   │   ├── bt_decorator.py
│   │   ├── bt_leafs.py
│   │   ├── hybrid_bt_nodes.py
│   │   ├── blackboard.py
│   │   ├── player_ai.py
│   │   └── pvp_ai.py
│   │
│   ├── entities/             # 엔티티 (5개)
│   │   ├── __init__.py
│   │   ├── hybrid_monster.py
│   │   ├── soulslike_boss.py
│   │   ├── player_controller.py
│   │   ├── hybrid_fsm.py
│   │   └── soulslike_fsm.py
│   │
│   ├── combat/               # 전투 시스템 (3개)
│   │   ├── __init__.py
│   │   ├── damage_calculator.py
│   │   ├── combat_simulator.py
│   │   └── pvp_simulator.py
│   │
│   ├── data/                 # 데이터 로더 (8개)
│   │   ├── __init__.py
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
│   │   ├── __init__.py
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
│       ├── __init__.py
│       ├── data_driven_builders_v2.py
│       └── ai_decision_visualizer.py
│
├── tools/                    # 밸런싱 도구 (9개)
│   ├── __init__.py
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
├── tests/                    # 테스트 파일 (16개)
│   ├── __init__.py
│   ├── test_*.py (모든 테스트 파일)
│   └── README.md
│
├── data/                     # CSV 데이터 (기존 유지)
│   ├── character_stats.csv
│   ├── monster_stats.csv
│   ├── items.csv
│   ├── armor_groups.csv
│   └── skills_v2.csv
│
├── docs/                     # 문서 (22개)
│   ├── README.md
│   ├── guides/
│   │   ├── EXE_빌드_가이드.md
│   │   ├── 용량최적화_가이드.md
│   │   ├── 실전_활용_가이드.md
│   │   └── OPTIMIZER_README.md
│   ├── design/
│   │   ├── BALANCE_DESIGN.md
│   │   ├── DESIGN_IMPROVEMENTS.md
│   │   └── BOSS_AI_TREE_EXPLANATION.md
│   ├── technical/
│   │   ├── AI_VISUALIZATION_GUIDE.md
│   │   ├── CAMERA_SYSTEM.md
│   │   ├── PERFORMANCE_OPTIMIZATION.md
│   │   └── SEPARATE_WINDOW_UPDATE.md
│   └── updates/
│       ├── MAIN_MENU_AI_UPDATE.md
│       ├── NODE_SIZE_UPDATE.md
│       └── PVP_시각화_수정사항.md
│
├── build_tools/              # 빌드 관련 (5개)
│   ├── build_exe.bat
│   ├── build_exe_lite.bat
│   ├── main_menu.spec
│   ├── main_menu_lite.spec
│   └── main_menu_folder.spec
│
├── logs/                     # 로그 (기존 유지)
├── build/                    # 빌드 임시 (기존 유지)
├── dist/                     # 빌드 결과 (기존 유지)
│
└── .gitignore                # Git 설정

```

---

## 장점

### 1. 명확한 카테고리 구분
- **src/**: 핵심 게임 로직
- **tools/**: 밸런싱 도구
- **tests/**: 테스트 파일
- **docs/**: 문서
- **build_tools/**: 빌드 스크립트

### 2. 찾기 쉬운 구조
- AI 관련은 `src/ai/`
- 시각화는 `src/visualization/`
- 데이터 로더는 `src/data/`

### 3. 확장성
- 새 모듈 추가 시 적절한 폴더에 배치
- 문서도 카테고리별 구분

### 4. 표준 Python 프로젝트 구조
- 다른 개발자가 이해하기 쉬움
- 포트폴리오로 제시하기 좋음

---

## Import 경로 변경 예시

### 기존
```python
from player_ai import PlayerAI
from soulslike_boss import SoulslikeBoss
```

### 변경 후
```python
from src.ai.player_ai import PlayerAI
from src.entities.soulslike_boss import SoulslikeBoss
```

---

## 주의사항

1. **main_menu.py는 루트 유지**
   - 진입점이므로 루트에 두는 것이 표준

2. **Import 경로 모두 업데이트 필요**
   - 모든 Python 파일의 import 수정

3. **빌드 스크립트 업데이트**
   - spec 파일의 경로 수정

4. **하위 호환성**
   - 기존 로그/결과 파일 경로 유지

---

## 실행 순서

1. 새 폴더 구조 생성
2. 파일 이동
3. `__init__.py` 파일 생성
4. Import 경로 업데이트
5. 빌드 스크립트 수정
6. 테스트 실행

---

이 구조로 변경하시겠습니까?
