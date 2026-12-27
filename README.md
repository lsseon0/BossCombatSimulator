# Soulslike Boss Fight Simulator

소울라이크(Dark Souls, Elden Ring 스타일) 전투 AI 시스템 - **Behavior Tree + FSM 하이브리드 아키텍처**

## 프로젝트 개요

이 프로젝트는 **게임 AI 프로그래밍**의 핵심 패턴인 **Behavior Tree(행동 트리)**와 **Finite State Machine(FSM)**을 결합한 하이브리드 아키텍처로 구현된 보스 전투 시뮬레이터입니다.

### 핵심 특징

- **하이브리드 AI 아키텍처**: Behavior Tree로 전략적 의사결정, FSM으로 복잡한 액션 실행
- **소울라이크 메커니즘**: Telegraph → Hit → Recovery 공격 패턴, 콤보 사이 Gap 오프닝
- **플레이어 메커니즘**: Dodge (i-frames), Parry (타이밍), Stamina 관리
- **Phase 시스템**: 보스 체력에 따라 3단계 — Phase 2 신규 패턴 해금, Phase 3 텔레그래프 단축
- **보스별 패턴 프리셋**: 15종 보스가 6가지 행동 트리(balanced + 프리셋 5종) 사용
- **실시간 시각화**: 4-Panel 인터페이스 + Lerp 카메라
- **속성 시스템**: 5가지 속성(물리/화염/얼음/번개/암흑) 공격·저항
- **데이터 드리븐**: CSV로 캐릭터 10종 / 보스 15종 / 스킬 31종 / 콤보 4종 / 프리셋 5종 관리

---

## 실행 방법

### 필요 라이브러리

```bash
pip install matplotlib numpy pandas

# 웹 대시보드를 쓸 때만
pip install dash plotly
```

### 메인 프로그램

```bash
python main_menu.py
```

| 메뉴 | 내용 |
|---|---|
| 1. PvE Visualization | 캐릭터·장비·보스·AI 난이도를 골라 전투 1회를 실시간 애니메이션으로 관전 |
| 2. PvE Simulation | 같은 조합을 여러 번 돌려 승률·통계 집계 (`logs/`에 CSV 저장) |
| 3. PvP Visualization | 캐릭터 vs 캐릭터 전투 관전 |
| 4. PvP Simulation | PvP 매치업 반복 분석 |

빌드된 실행 파일은 `dist/SoulslikeCombatSimulator/SoulslikeCombatSimulator.exe` (빌드 방법: [docs/guides/EXE_빌드_가이드.md](docs/guides/EXE_빌드_가이드.md)).

### 장비 vs 보스 분석

```bash
python run_equipment_analysis.py     # 또는 장비분석_실행.bat 더블클릭
```

설정과 결과 해석은 [장비분석_사용법.txt](장비분석_사용법.txt) 참고. 결과는 `analysis_results/`에 CSV + 히트맵 PNG로 저장됩니다.

---

## 아키텍처

### 3계층 하이브리드 구조

```
┌──────────────────────────────────────────────┐
│  Behavior Tree (전략 레이어)                  │
│  - Phase 조건으로 패턴 해금 (CheckPhase)      │
│  - 거리 체크 · 쿨다운(게임 시간 기준)         │
│  - 쿨다운이 끝난 공격 중 무작위 선택          │
└──────────────┬───────────────────────────────┘
               ▼
┌──────────────────────────────────────────────┐
│  FSM Actions (실행 레이어)                    │
│  - Telegraph → Hit → Recovery                │
│  - 콤보: Telegraph → Hit → Gap → … → Recovery │
│  - 타이밍 제어, 취약(vulnerable) 상태 관리     │
└──────────────┬───────────────────────────────┘
               ▼
┌──────────────────────────────────────────────┐
│  Entity System (물리/전투 레이어)             │
│  - 위치, 속도, 체력, Phase 전환               │
│  - 속성 피해 계산 (DamageCalculator)          │
└──────────────────────────────────────────────┘
```

### 보스 Behavior Tree 모양

```
AlwaysRunning "Forever"
└── Selector "Root"
    ├── RandomSelector "Attack Pool"        ← 쿨다운 있는 공격·콤보 (무작위 순서)
    │   └── Sequence <공격 이름>
    │       ├── CheckPhase (min_phase ≥ 2인 경우만)
    │       ├── HasTarget
    │       ├── CheckDistance (≤ 115)
    │       └── Cooldown → ExecuteFSMAction (공격 FSM 실행)
    ├── Sequence "Basic Swipe"              ← 쿨다운 0 공격: 풀에 쓸 게 없을 때만
    └── Sequence "Approach"                 ← 사거리 밖이면 접근
```

`src/utils/data_driven_builders_v2.py`가 CSV(`skills_v2.csv`, `skill_groups.csv`)를 읽어 이 트리를 만듭니다.

---

## 파일 구조

```
main_menu.py                 메인 실행 파일 (PvE/PvP 시각화·시뮬레이션)
run_equipment_analysis.py    장비 vs 보스 분석
src/
  ai/          bt_node · bt_composite · bt_decorator · bt_leafs · blackboard   Behavior Tree
               hybrid_bt_nodes (ExecuteFSMAction) · player_ai · pvp_ai
  entities/    hybrid_monster (Entity, HybridMonster) · soulslike_boss · player_controller
               hybrid_fsm (ActionFSM 엔진)
  data/        stat_loader · skill_data_loader_v2 · skill_fsm_factory_v2 · stat_factory
               equipment_loader · csv_utils · resource_path
  combat/      combat_simulator · damage_calculator · pvp_simulator
  utils/       data_driven_builders_v2 (보스 BT 빌더) · ai_decision_visualizer
  visualization/ soulslike_visualizer (4-Panel) · boss/pvp visualizer · ai_window_visualizer
tools/         밸런스·분석 도구 (아래 참고)
data/          character_stats · monster_stats · skills_v2 · skill_groups · items · armor_groups (.csv)
docs/          설계/기술/가이드 문서, implementation_report.html (구현 점검 리포트)
```

---

## 게임 메커니즘

### 플레이어 메커니즘

수치는 캐릭터별로 `data/character_stats.csv`에 있습니다. 아래는 기본 캐릭터 **Hunter** 기준입니다.

| 행동 | 수치 | 비고 |
|---|---|---|
| **Dodge** | i-frame 0.3s · 25 스태미나 · 쿨다운 0.8s | 무적 시간 동안 모든 공격 회피 |
| **Parry** | 창 0.2s · 15 스태미나 · 쿨다운 1.5s | 창 안이면 무효화, 늦으면 **1.5배 피해 + 1.5s 스턴**. 패링 불가 공격에는 효과 없음 |
| **Attack** | 50 데미지 · 20 스태미나 · 사거리 120 | 보스가 취약(Recovery/Gap) 상태면 **1.5배** |
| **Stamina** | 최대 100 · 초당 20 회복 | **Idle 상태에서만** 회복 |

### 보스 공격 (data/skills_v2.csv)

데미지는 `damage_multiplier × 보스 공격력`에 방어력·속성 저항을 적용해 계산합니다 (`src/combat/damage_calculator.py`). 주요 공격:

| 공격 | Telegraph | 위험도 | 배율 | 패링 | Recovery | 해금 |
|---|---|---|---|---|---|---|
| Heavy Slam | 1.2s | HIGH | ×1.6 | 불가 | 2.0s | Phase 1 |
| Quick Swipe | 0.4s | MEDIUM | ×0.8 | 가능 | 1.2s | Phase 1 |
| Lethal Thrust | 0.8s | LETHAL | ×2.4 | 가능 | 1.8s | Phase 1 |
| Grab Attack | 1.0s | LETHAL | ×2.0 (dark) | 불가 | 2.5s | **Phase 2** |
| AOE Explosion | 1.5s | HIGH | ×1.8 (fire) | 불가 | 3.0s | **Phase 2** |
| Shadow Strike | 없음 | LETHAL | ×1.8 (dark) | 불가 | 1.5s | Phase 1 |
| Basic Swipe | 없음 | LOW | ×0.5 | 불가 | 0.4s (취약 아님) | Phase 1 |

그 외 Spin Attack, Ground Pound, Dash Strike, Tail Swipe, Flame Breath, Ice Spikes, Charge Ram, Uppercut, Sweep Kick, Overhead Smash, Energy Blast 등 총 20종 공격 스킬이 있습니다.

### 콤보 (data/skill_groups.csv)

| 콤보 | 구성 | 특징 |
|---|---|---|
| 3-Hit Combo | Light → Gap 0.7s → Medium → Gap 0.5s → Finisher → Recovery 2.5s | 갭 동안 미니 오프닝 |
| Double Smash | Heavy → Gap 0.3s → Heavy → Recovery 2.0s | HIGH 텔레그래프 |
| Shadow Flurry | Light → Gap → Light → Gap → Medium → Recovery 1.5s | 0.3s 짧은 텔레그래프 |
| Feint Strike | 텔레그래프 0.6s → 멈칫 0.3s → Heavy → Recovery 1.5s | 조급한 회피를 처벌 |

콤보의 Gap과 Recovery 동안 보스는 취약 상태(받는 피해 1.5배)가 됩니다.

### 보스 프리셋

`monster_stats.csv`의 `skill_preset` 열이 보스가 쓸 패턴 세트를 정합니다.

| 프리셋 | 보스 | 구성 |
|---|---|---|
| `balanced` | Cursed Knight, Training Dummy, Goblin Scout | 3-Hit Combo, Double Smash, Heavy Slam, Quick Swipe, Lethal Thrust, Spin, Dash, (P2) Grab, AOE |
| `fire_dragon_set` | Fire Dragon, Poison Drake, Corrupted Mage | (P2) AOE Explosion, Flame Breath, Charge Ram, Tail Swipe, Quick Swipe |
| `ice_titan_set` | Ice Titan | Double Smash, Ice Spikes, Ground Pound, Overhead Smash, Sweep Kick |
| `shadow_assassin_set` | Shadow Demon, Speed Demon | Shadow Flurry, Feint Strike, Shadow Strike, (P2) Grab, Lethal Thrust, Dash Strike, Quick Swipe |
| `heavy_knight_set` | Ancient Golem, Frost Giant, Elite Guard | 3-Hit Combo, Double Smash, Heavy Slam, Overhead Smash, Charge Ram, Quick Swipe |
| `berserker_set` | Berserker Chief, Fragile Tyrant, Nightmare King | 3-Hit Combo, (P2) AOE Explosion, Lethal Thrust, Uppercut, Spin, Sweep Kick |

모든 프리셋은 쿨다운이 없는 **Basic Swipe**를 빈틈 메우기용으로 가집니다.

---

### Phase 시스템

전환 시점과 배율은 보스별로 `monster_stats.csv`에서 정합니다 (기본 50% / 25%).

**Phase 1** - 학습 단계
- 기본 패턴, 원래 길이의 텔레그래프

**Phase 2** (`phase2_hp_threshold`, 보통 HP 50%)
- 속도·데미지 배율 적용 (`phase2_speed_mult`, `phase2_damage_mult` — 예: Cursed Knight ×1.2 / ×1.2)
- `min_phase = 2`인 패턴 해금 — **Grab Attack, AOE Explosion**

**Phase 3** (`phase3_hp_threshold`, 보통 HP 25%) - 광폭화
- 속도·데미지 배율 적용 (예: Cursed Knight ×1.3 / ×1.6) — 기본 수치 기준 배율이며 누적되지 않음
- **텔레그래프 단축**: 모든 예고 시간 × `phase3_telegraph_mult` (기본 0.75)

---

## 플레이어 AI (Read & React)

`src/ai/player_ai.py`의 `PlayerAI`는 보스 텔레그래프를 보고 대응합니다.

- **LETHAL** → 회피 (회피가 불가능하고 패링 가능한 공격일 때만 패링)
- **HIGH** → 회피, 스태미나 50 미만이면 패링으로 절약 (패링 가능한 공격일 때만)
- **MEDIUM / LOW** → 패링, 패링 불가 공격이면 회피
- 보스가 취약(Recovery/Gap)하면 공격으로 응징
- `ai_skill`(0~1)은 텔레그래프에 반응할 확률

보스는 텔레그래프 중 `current_attack_parryable`(패링 가능 여부)와 `next_hit_at`(타격 시점)을 노출합니다. AI는 최소 반응 시간(회피 0.3s / 패링 0.15s) 이후, **타격이 i-frame·패링 창의 한가운데 오도록** 입력 시점을 맞춥니다. 콤보는 Gap 동안 다음 타격을 짧게 예고합니다.

---

## 디자인 패턴

- **Strategy Pattern**: Behavior Tree로 전략 선택
- **State Pattern**: FSM으로 상태 전환
- **Composite Pattern**: BT 노드 구조
- **Builder / Factory Pattern**: CSV → BT, CSV → FSM 생성
- **Hybrid Architecture**: BT (전략) + FSM (실행)

## 클래스 계층 구조

```
Entity (src/entities/hybrid_monster.py)
└── HybridMonster (BT + FSM)
    └── SoulslikeBoss (Phase, Telegraph, Vulnerable)
Player (src/entities/player_controller.py, Dodge/Parry/Attack)
```

---

## 핵심 컨셉

1. **Read & React** — 텔레그래프 위험도와 패링 가능 여부를 보고 회피/패링 선택
2. **Risk vs Reward** — 패링: 높은 위험, 낮은 스태미나 / 회피: 낮은 위험, 높은 스태미나
3. **Punish Windows** — 공격 후 Recovery, 콤보 사이 Gap. 큰 공격 = 큰 오프닝
4. **Stamina Management** — 회피 남발 = 스태미나 고갈 = 위험

---

## 시각화

### 4-Panel Display (`src/visualization/soulslike_visualizer.py`)

1. **Arena (좌상)** — 플레이어/보스 위치, 텔레그래프 색상, 취약 상태, 카메라 추적
2. **Combat Status (우상)** — HP, Stamina, Phase, 쿨다운, I-Frame
3. **Action Timeline (좌하)** — 보스/플레이어 행동 히스토리
4. **Combat Stats (우하)** — 회피/패링/공격 성공 횟수, 받은 데미지

### 카메라

Lerp 기반으로 플레이어와 보스의 중점을 따라갑니다. smoothness 0.05~0.5 (기본 0.15).

```python
visualizer = SoulslikeVisualizer(boss, player, camera_smoothness=0.15)
```

자세한 내용은 [docs/technical/CAMERA_SYSTEM.md](docs/technical/CAMERA_SYSTEM.md) 참고.

### 브라우저 전투 리플레이 (`docs/battle_viewer.html`)

실제 시뮬레이터(같은 엔티티·AI·dt 0.1)로 보스 × 캐릭터 전투를 돌리며 매 틱을 기록하고, 브라우저에서 재생합니다. matplotlib 없이 파일 하나로 열립니다.

```bash
python tools/build_viewer.py                  # 전 조합(15×10) 1전씩, 약 6 MB
python tools/build_viewer.py --battles 3      # 조합당 3전
python tools/build_viewer.py --boss cursed_knight --character tank --battles 10
```

- **아레나**: 위치, 보스 공격 사거리, 예고 위험도(색이 차오르는 링), 타격 순간, 빈틈(초록 링), 회피 잔상·무적, 패링 방패, 데미지 숫자, Phase 전환
- **패널**: 보스 HP(Phase 경계 표시)·현재 **BT 노드**·**FSM 상태**, 플레이어 HP·스태미나·상태·회피/패링/피격/반격 횟수
- **재생**: 0.5~8배속, 타임라인 탐색(피격·반격·Phase 표시), 한 틱씩 이동(`,` `.`), 게임 로그 동기화

이 파일은 기록을 재생만 합니다. 스탯을 바꿔 가며 보려면 아래 실시간 모드를 쓰세요.

### 실시간 시뮬레이터 (`tools/live_server.py`)

같은 화면에 **스탯 편집 패널**이 붙은 버전입니다. 로컬 서버가 요청마다 실제 Python 엔진으로 전투를 계산합니다(1전 약 40 ms).

```bash
python tools/live_server.py              # http://127.0.0.1:8765 이 브라우저로 열림 (Ctrl+C 종료)
```

포트가 이미 사용 중이면 다음 빈 포트(8766, 8767, …)를 자동으로 씁니다. 실제 주소는 콘솔에 출력됩니다. 시작 포트는 `--port`로 바꿀 수 있습니다.

- 보스 10개·캐릭터 14개 스탯과 AI 반응 성공률을 바꾸면 바로 다시 싸움 (자동 실행 끄기 가능)
- 같은 시드로 다시 싸워 스탯 차이만 비교, 🎲 새 시드로 다른 판
- **승률 측정**: 현재 값으로 N전(기본 50) → 결과가 "바꾼 값 / 승률" 기록표에 쌓임
- 바꾼 값은 메모리에서만 쓰이고 CSV에는 저장되지 않음 (영구 반영은 `data/*.csv` 또는 `retune_balance.py`)

---

## 밸런스 도구

모든 도구는 `tools/`에 있고, 어느 위치에서든 `python tools/<이름>.py` 또는 프로젝트 루트에서 `python -m tools.<이름>`으로 실행합니다.

### 올인원 메뉴

```bash
python tools/balance_menu.py
```

| 번호 | 기능 |
|---|---|
| 1 | Quick Balance Check — 보스·캐릭터 승률 빠른 점검 |
| 2 | Interactive Dashboard — 웹 대시보드 (http://127.0.0.1:8050, dash 필요) |
| 3 | Optimize Single Boss — 목표 승률(60%)에 맞는 스탯 탐색 (Random Search / Simulated Annealing) |
| 4 | Optimize All Bosses — 주요 보스 일괄 최적화 |
| 5 / 6 | Apply Recommendations — `monster_stats.csv`에 적용 (6은 미리보기만) |
| 7 | Demo & Tutorial |
| 8 | Full Balance Analysis — PvE 상세 리포트 |
| 9 / A | PvP Balance Analysis / Tuning |

### 개별 실행

```bash
python tools/quick_balance_check.py 5        # 조합당 5전
python tools/interactive_dashboard.py         # 웹 대시보드
python tools/analyze_balance.py               # 상세 분석
```

### 시뮬레이션 기반 재조정

```bash
python tools/retune_balance.py bosses                 # 미리보기
python tools/retune_balance.py bosses --apply         # monster_stats.csv 갱신 (백업 생성)
python tools/retune_balance.py characters             # 직업 간 격차 축소안 미리보기
python tools/retune_balance.py characters --apply     # character_stats.csv 갱신 (백업 생성)
```

- **bosses**: 보스별로 공격력 × k, HP × √k 하나의 배율만 이분 탐색 — 방어·속성·Phase·스킬 구성(보스 개성)은 그대로. 목표 승률(AI 0.85, 전 캐릭터 평균)은 등급별: 입문(Training Dummy, Goblin Scout) 90%, 일반 65%, 엔드게임(Nightmare King) 40%.
- **characters**: 직업 정체성을 지키며 격차를 줄이는 2단계
  1. **압축** — 승률에 영향이 큰 스탯 11개(HP, 방어, 공격력, 이동속도, 스태미나·회복, 회피/패링/공격 스태미나 비용, 회피/패링 쿨다운)를 직업 평균 쪽으로 절반씩 당김: `new = 평균 + 0.5 × (기존 − 평균)`. 순위는 그대로 (Tank가 여전히 HP·방어 1위, Glass Cannon이 HP 최하위·공격력 공동 1위).
  2. **미세 조정** — 그래도 50~80% 밖이면 HP → 방어 → 공격력 → 공격 스태미나 비용 순으로 이분 탐색. 값은 순위 이웃 사이로 제한.
  - 끝에 전 스탯의 직업 간 순위가 유지됐는지 검사. 캐릭터 조정 후에는 `bosses`를 한 번 더 돌려 보스 목표를 다시 맞춤.

### 현재 밸런스 (2026-12-21, AI 0.85, 조합당 50전)

| | 수치 |
|---|---|
| 보스 평균 승률 | 일반 보스 61~70%, 입문 86%·87%, 엔드게임 43% |
| 전체 평균 / 0%·100% 극단 조합 | 66% / 7% |
| 캐릭터 평균 승률 | Master 79 · Rogue 74 · Tank 74 · Knight 71 · Speedster 67 · Parry Master 66 · Warrior 65 · Hunter 62 · Berserker 54 · Glass Cannon 50 |

재조정 전에는 Knight 97% ~ Glass Cannon 30%였음. 백업(로컬 전용, 저장소에는 미포함): `data/*.csv.backup_*`.

### 구현 점검 리포트

README 항목별 구현 여부, 보스별 행동 트리, 스킬·콤보 타이밍, 실제 발동 빈도, 승률 히트맵을 한 페이지 HTML로 만듭니다.

```bash
python -m tools.build_report        # 조합당 50전 (약 30초)
python -m tools.build_report 20     # 빠르게
```

결과: [docs/implementation_report.html](docs/implementation_report.html)

### 관련 문서

- 빠른 시작: [docs/guides/실전_활용_가이드.md](docs/guides/실전_활용_가이드.md)
- 상세 매뉴얼: [docs/design/BALANCE_TOOLS_README.md](docs/design/BALANCE_TOOLS_README.md)

---

## 데이터 확장

| 하고 싶은 것 | 수정할 파일 |
|---|---|
| 새 공격 추가 | `data/skills_v2.csv` 행 추가 (`skill_type=attack`, 해금 시점은 `min_phase`) |
| 새 콤보 추가 | `data/skill_groups.csv`에 `group_type=combo` 행 — `skill_sequence`에 hit/gap/recovery 스킬 ID를 `\|`로 연결, recovery는 마지막 |
| 보스 패턴 세트 | `data/skill_groups.csv`에 `group_type=preset` 행 — 공격 ID와 콤보 ID를 `\|`로 나열 |
| 보스 추가/조정 | `data/monster_stats.csv` (`skill_preset`, Phase 배율, `phase3_telegraph_mult`) |
| 캐릭터 추가 | `data/character_stats.csv` |

알 수 없는 프리셋·스킬·콤보 ID는 경고를 출력합니다 (`[BossTree] WARNING ...`).

---

## 기술 스택

- **Language**: Python 3.x
- **Visualization**: Matplotlib (+ Dash/Plotly 대시보드)
- **Data**: CSV, Pandas, NumPy
- **Architecture**: OOP, Design Patterns

## 확장 가능성

- 다양한 무기 타입
- 추가 보스 패턴
- 플레이어 스킬 트리
- 멀티플레이어 지원
- 강화학습 AI (reinforcement learning)
- 절차적 패턴 생성

## 라이선스

MIT License

## 작성자

게임 AI 프로그래밍 포트폴리오 프로젝트
