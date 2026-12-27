# 보스 전투 시뮬레이터

보스가 공격을 예고한 순간부터 캐릭터가 회피하거나 패링하고 반격하기까지의 과정을 재생합니다. 스탯이나 AI의 반응 성공률을 바꿔 같은 대결을 여러 번 돌릴 수 있습니다.

![실시간 시뮬레이터에서 Hunter와 Cursed Knight가 싸우는 모습](docs/images/live_battle.gif)

*실시간 시뮬레이터 화면 — Hunter vs Cursed Knight, 시드 2의 36.7초부터 9초*

**패링 판정 시간을 늘리면 더 자주 이길까?**

Hunter와 Cursed Knight의 전투를 조건별로 300회씩 돌렸습니다. 패링 판정 시간을 0.2초에서 0.3초로 늘렸을 때 승률은 70%에서 69%로 거의 달라지지 않았습니다. 이 AI는 타격 시점이 패링 판정 구간의 한가운데 오도록 입력합니다. 사람이 직접 조작할 때도 같은 결과가 나온다고 보기는 어렵습니다.

[스탯별 승률 비교](#사용-예-어떤-스탯이-승패를-가르나) · [전투 화면 읽는 법](#전투-화면-읽는-법)

## 빠른 시작

```bash
git clone https://github.com/lsseon0/BossCombatSimulator.git
cd BossCombatSimulator
pip install numpy
python tools/live_server.py
```

**목차** · [실시간 전투 시뮬레이터](#실시간-전투-시뮬레이터) · [다른 실행 방법](#다른-실행-방법) · [아키텍처](#아키텍처) · [게임 메커니즘](#게임-메커니즘) · [플레이어 AI](#플레이어-ai-read--react) · [밸런스 도구](#밸런스-도구) · [데이터 확장](#데이터-확장)

## 프로젝트 개요

보스는 행동 트리(Behavior Tree)로 다음 행동을 고르고, 유한 상태 기계(FSM)로 공격 예고, 타격, 후딜레이를 순서대로 처리합니다.

### 핵심 특징

- **하이브리드 AI 아키텍처**: Behavior Tree로 전략적 의사결정, FSM으로 복잡한 액션 실행
- **소울라이크 메커니즘**: Telegraph → Hit → Recovery 공격 패턴, 콤보 사이 Gap 오프닝
- **플레이어 메커니즘**: Dodge (i-frames), Parry (타이밍), Stamina 관리
- **Phase 시스템**: 보스 체력에 따라 3단계 — Phase 2 신규 패턴 해금, Phase 3 텔레그래프 단축
- **보스별 패턴 프리셋**: 15종 보스가 6가지 행동 트리(balanced + 프리셋 5종) 사용
- **실시간 웹 시뮬레이터**: 스탯을 바꾸면 실제 엔진이 즉시 다시 싸우고, AI의 판단 과정을 틱 단위로 표시
- **데스크톱 시각화**: matplotlib 4-Panel 화면 + Lerp 카메라
- **속성 시스템**: 5가지 속성(물리/화염/얼음/번개/암흑) 공격·저항
- **데이터 드리븐**: CSV로 캐릭터 10종 / 보스 15종 / 스킬 31종 / 콤보 4종 / 프리셋 5종 관리

---

## 실시간 전투 시뮬레이터

브라우저에서 보스·캐릭터·스탯·AI 실력을 바꾸면, 로컬 Python 서버가 **실제 전투 엔진으로 그 자리에서 새 전투를 계산**해 보여 주는 도구입니다. 전투가 어떻게 흘러가는지 눈으로 보고, 스탯 하나가 승률을 얼마나 바꾸는지 바로 측정할 수 있습니다.

![실시간 시뮬레이터 전체 화면](docs/images/live_overview.png)

### 실행

```bash
pip install numpy                        # 이 도구는 numpy만 있으면 됩니다
python tools/live_server.py              # 브라우저가 자동으로 열림 (Ctrl+C로 종료)
```

| 옵션 | 설명 |
|---|---|
| `--port 9000` | 시작 포트 변경 (기본 8765) |
| `--no-browser` | 브라우저를 자동으로 열지 않음 |

포트가 이미 사용 중이면 다음 빈 포트(8766, 8767, …)를 자동으로 씁니다. 실제 주소는 콘솔에 출력됩니다. 서버는 `127.0.0.1`에만 열리므로 다른 PC에서는 접속할 수 없습니다.

### 동작 원리

```mermaid
sequenceDiagram
    participant U as 브라우저
    participant S as live_server.py
    participant E as 전투 엔진 (BT + FSM, PlayerAI)
    U->>S: POST /api/battle (보스, 캐릭터, AI, 시드, 바꾼 스탯)
    S->>S: 바꾼 스탯을 메모리에만 적용
    loop 0.1초 틱, 승패가 날 때까지 (최대 300초)
        S->>E: PlayerAI → Player → Boss 순서로 갱신
        E-->>S: 위치 · HP · BT 노드 · FSM 상태 · 로그
    end
    S->>S: 스탯을 원래 값으로 복원
    S-->>U: 전체 틱 기록 (JSON)
    U->>U: 틱 사이를 보간해 재생
```

1. **값을 바꾸면** 0.35초 뒤 자동으로 요청이 나갑니다. 입력하는 동안 요청이 쌓이지 않게 하기 위한 지연입니다.
2. **서버가 전투 한 판을 끝까지 계산**합니다. 60초짜리 전투(약 600틱)가 보통 수십 ms 안에 끝납니다.
3. **브라우저가 기록을 재생**합니다. 0.1초 간격의 틱 사이를 보간해 부드럽게 움직이고, 배속과 되감기도 자유롭습니다.

즉 화면을 그리면서 한 틱씩 계산하는 방식이 아니라, **요청할 때마다 새로 계산한 전투를 받아서 재생**하는 방식입니다. 그래서 결과를 기다리지 않고 원하는 순간으로 바로 이동할 수 있습니다. 전투 규칙은 모두 Python 엔진에 있고, JavaScript는 화면만 그립니다.

### 전투 화면 읽는 법

| 공격 예고 (Telegraph) | 회피 (Dodge) |
|:---:|:---:|
| ![공격 예고](docs/images/live_tele.png) | ![회피](docs/images/live_dodge.png) |
| 링이 바깥 점선(공격 사거리)까지 차오르면 타격. 색은 위험도 | 파란 점선 = 무적(i-frame). 붉게 번쩍인 순간이 타격 판정 |
| **패링 (Parry)** | **빈틈 (Recovery / Gap)** |
| ![패링](docs/images/live_parry.png) | ![빈틈](docs/images/live_open.png) |
| 보스 쪽으로 청록색 방패. 패링 창 안에서 맞으면 피해 무효 | 초록 링 = 보스 취약. 이때 넣는 공격은 피해 1.5배 |

| 표시 | 의미 |
|---|---|
| 노랑 / 빨강 / 보라 링 | 예고 위험도 MEDIUM / HIGH / LETHAL |
| 보스 안의 `P1` `P2` `P3` | 현재 Phase. 바뀌는 순간 `PHASE 2` 배너 표시 |
| 떠오르는 숫자 | 피해량 (초록 `+`는 회복) |
| 재생 바의 눈금 | 피격(빨강) · 반격(초록) · Phase 전환(보라) 시점 |

**오른쪽 패널**은 AI 내부 상태를 틱 단위로 보여 줍니다.

- **BT 노드** — 보스의 행동 트리가 지금 고른 행동 (예: `Heavy Slam`)
- **FSM 상태** — 그 행동의 진행 단계 (예: `Heavy Slam: Telegraph[Heavy Slam]` → `Hit` → `Recovery`)
- **플레이어** — HP, 스태미나, 현재 상태, 회피·패링·피격·반격 누적 횟수
- **전투 로그** — AI의 판단 이유(`[AI] PUNISH! Attacking during opening!`)와 FSM 전이까지 화면과 같은 시점으로 표시. `AI 판단`, `FSM 전이` 체크박스로 숨길 수 있음

**재생 조작**: `Space` 재생/정지 · `←` `→` 1초 이동 · `,` `.` 한 틱 이동 · 0.5~8배속 · 재생 바 드래그

### 스탯 바꿔 보기

![스탯 편집 패널과 승률 기록](docs/images/live_controls.png)

이름 옆의 회색 숫자가 원래 값이고, 바꾼 칸은 파란 테두리로 표시됩니다.

| 조작 | 하는 일 |
|---|---|
| **AI 반응 성공률** | 플레이어 AI가 공격 예고에 반응할 확률 (0~100%, 기본 85%). 플레이어 실력에 해당 |
| **시드** | 난수 고정. 시드와 스탯이 같으면 항상 똑같은 전투가 나옴 |
| **🎲 새 시드** | 같은 조건에서 다른 전개 보기 |
| **바꾸면 자동 실행** | 끄면 여러 값을 바꾼 뒤 `⚔ 전투 실행`으로 한 번에 적용 |
| **📊 승률 측정** | 현재 설정으로 N전(기본 50, 최대 500)을 돌려 아래 표에 기록 |
| **원래 값으로** | 선택한 보스·캐릭터의 스탯을 CSV 값으로 되돌림 |

| 대상 | 편집할 수 있는 스탯 |
|---|---|
| 보스 (10개) | HP, 공격력, 방어력, 이동 속도, 공격 사거리, Phase 2·3 진입 HP 비율, Phase 2·3 피해 배율, Phase 3 예고 시간 배율 |
| 캐릭터 (14개) | HP, 방어력, 공격력, 스태미나, 스태미나 회복, 이동 속도, 무적 시간, 회피 쿨다운·비용, 패링 창·쿨다운·비용, 공격 비용·쿨다운 |

바꾼 값은 메모리에서만 쓰이고 **CSV에는 저장되지 않습니다**. 영구히 반영하려면 `data/*.csv`를 직접 고치세요.

### 사용 예: 어떤 스탯이 승패를 가르나?

Hunter vs Cursed Knight에서 값을 **하나씩만** 바꿔 300전씩 측정한 결과입니다 (`/api/winrate`, 시드 42).

| 바꾼 값 | 승률 | 평균 전투 시간 |
|---|---:|---:|
| 기본값 (AI 85%) | 70% | 63초 |
| 보스 공격력 49 → 78 | 27% | 52초 |
| 캐릭터 HP 310 → 465 | 99% | 66초 |
| 패링 창 0.2초 → 0.3초 | 69% | 63초 |
| AI 반응 성공률 85% → 50% | 19% | 45초 |
| AI 반응 성공률 85% → 100% | 90% | 68초 |

- **실력(반응률)의 영향이 큽니다.** 스탯이 같아도 반응률에 따라 승률이 19%에서 90%까지 벌어집니다.
- **패링 창을 늘려도 승률은 거의 그대로입니다.** AI가 타격이 창 한가운데 오도록 입력 시점을 맞추므로, 창이 이미 충분히 넓은 것으로 보입니다.
- 반대로 반응률 100%에서도 10%는 집니다. 예고가 없는 공격이나 스태미나·쿨다운 부족은 반응만으로 막을 수 없습니다.

> 화면의 승률 측정은 매번 다른 난수를 쓰므로, 50전으로는 ±13%p 정도 흔들릴 수 있습니다. 작은 차이를 비교할 때는 300전 이상을 권장합니다.

### HTTP API

화면 없이 스크립트에서도 쓸 수 있습니다. 둘 다 JSON `POST`입니다.

| 경로 | 요청 | 응답 |
|---|---|---|
| `/api/battle` | `boss`, `character`, `ai`, `seed`, `boss_stats`, `char_stats` | 승자, 전투 시간, 틱별 기록(`f`), 이벤트 로그(`e`), 사용한 시드 |
| `/api/winrate` | 위와 같음 + `n` (1~500) | 승·패·시간초과 비율, 평균 전투 시간 |

`boss`와 `character`만 필수입니다. ID는 `data/monster_stats.csv`, `data/character_stats.csv`의 첫 열입니다.

```python
import json, urllib.request

body = {
    "boss": "cursed_knight", "character": "default_hunter",
    "ai": 0.85, "n": 300, "seed": 42,
    "boss_stats": {"attack_damage": 78},      # 바꿀 스탯만 (CSV 열 이름)
}
req = urllib.request.Request("http://127.0.0.1:8765/api/winrate",
                             json.dumps(body).encode(), {"Content-Type": "application/json"})
print(json.load(urllib.request.urlopen(req)))
# {'n': 300, 'win': 0.273..., 'loss': 0.726..., 'timeout': 0.0, 'avgTime': 51.9..., 'ms': ...}
```

### 서버 없이 보기 — 리플레이 파일

`docs/battle_viewer.html`은 미리 기록한 150개 전투(보스 15 × 캐릭터 10)를 담은 파일입니다. 화면은 같지만 스탯 편집은 없습니다. GitHub에서는 코드로 보이므로, 내려받아 브라우저로 여세요.

```bash
python tools/build_viewer.py                  # 전 조합 1전씩 다시 기록 (약 6 MB)
python tools/build_viewer.py --boss cursed_knight --character tank --battles 10
```

---

## 다른 실행 방법

### 필요 라이브러리

```bash
pip install numpy                          # 실시간 시뮬레이터, 리플레이 생성
pip install matplotlib networkx            # main_menu.py (데스크톱 시각화)
pip install pandas seaborn dash plotly     # 밸런스 도구, 웹 대시보드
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

실행 파일(exe)은 저장소에 없으며 직접 빌드할 수 있습니다 (빌드 방법: [docs/guides/EXE_빌드_가이드.md](docs/guides/EXE_빌드_가이드.md)).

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
tools/         live_server (실시간 시뮬레이터) · build_viewer (리플레이) · 밸런스·분석 도구
data/          character_stats · monster_stats · skills_v2 · skill_groups · items · armor_groups (.csv)
docs/          설계/기술/가이드 문서, implementation_report.html (구현 점검 리포트)
```

---

## 게임 메커니즘

### 플레이어 메커니즘

수치는 캐릭터별로 `data/character_stats.csv`에 있습니다. 아래는 기본 캐릭터 **Hunter** 기준입니다.

| 행동 | 수치 | 비고 |
|---|---|---|
| **Dodge** | i-frame 0.3s · 26 스태미나 · 쿨다운 0.8s | 무적 시간 동안 모든 공격 회피 |
| **Parry** | 창 0.2s · 15 스태미나 · 쿨다운 1.55s | 창 안이면 무효화, 늦으면 **1.5배 피해 + 1.5s 스턴**. 패링 불가 공격에는 효과 없음 |
| **Attack** | 54 데미지 · 20 스태미나 · 사거리 120 | 보스가 취약(Recovery/Gap) 상태면 **1.5배** |
| **Stamina** | 최대 104 · 초당 21 회복 | **Idle 상태에서만** 회복 |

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

아래는 모든 공격의 구간 길이입니다. 파랑(예고)은 대응할 시간, 초록(빈틈)은 반격할 시간입니다.

![보스 스킬과 콤보의 구간별 타이밍](docs/images/skill_timing.png)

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

## 데스크톱 시각화

`python main_menu.py`의 1번 메뉴에서 볼 수 있는 matplotlib 화면입니다.

![4-Panel 데스크톱 화면](docs/images/desktop_4panel.png)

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
| 캐릭터 평균 승률 | Master 79 · Rogue 74 · Tank 73 · Knight 71 · Speedster 67 · Parry Master 66 · Warrior 65 · Hunter 62 · Berserker 53 · Glass Cannon 50 |

![보스 × 캐릭터 승률 히트맵](docs/images/winrate_heatmap.png)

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
- **Web**: Python 표준 라이브러리 HTTP 서버 + HTML Canvas / JavaScript (프레임워크 없음)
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
