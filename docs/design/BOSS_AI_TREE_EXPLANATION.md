# Boss AI 트리가 표시되지 않는 이유

## 🔍 현상

PvE Visualization 모드에서 AI Decision Tree를 활성화하면:
- **Player AI 패널 (왼쪽)**: ✅ 정상 표시됨
- **Boss AI 패널 (오른쪽)**: ❌ "No Behavior Tree" 메시지만 표시

```
┌─────────────────────────────────────────┐
│     Combat Arena                        │
├─────────────────────────────────────────┤
│     Stats Panel                         │
├──────────────────┬──────────────────────┤
│  Player AI       │   Boss BT            │
│  (정상 작동)     │   (No BT 표시)       │
│                  │                      │
│  🟡 [Check]      │   Boss               │
│    ↓             │   (No Behavior Tree) │
│  🟢 [React]      │                      │
└──────────────────┴──────────────────────┘
```

## 🎯 원인

### Boss가 Behavior Tree를 사용하지 않음

현재 프로젝트의 Boss는 **Behavior Tree 기반이 아닙니다**. 대신 다른 AI 시스템을 사용합니다:

#### 1. **FSM 기반 Boss** (`soulslike_boss.py`)
- **상태 머신 (Finite State Machine)** 사용
- 상태: Idle, Approach, Telegraphing, Attacking, Recovering 등
- `bt_root` 속성이 **없음**

```python
# soulslike_boss.py에서
class SoulslikeBoss:
    def __init__(self, ...):
        # ❌ self.bt_root가 없음!
        self.state = BossState.IDLE
        self.phase = 1
        # FSM 기반 로직
```

#### 2. **코드 확인 결과**
```bash
$ grep -r "self.bt_root" soulslike_boss.py
# 결과: (찾을 수 없음)
```

### 시각화 코드의 동작

`boss_visualizer_with_ai.py`:
```python
# Boss BT 가져오기 시도
boss_bt_root = boss.bt_root if hasattr(boss, 'bt_root') else None

# BT가 없으면 placeholder 표시
if boss_bt_root is not None:
    self.boss_bt_viz = BehaviorTreeVisualizer(...)
else:
    # ❌ 여기로 옴 - "No Behavior Tree" 표시
    self.ax_boss_bt.text(0.5, 0.5, "Boss\n(No Behavior Tree)", ...)
```

## 📊 현재 AI 시스템 구조

| 엔티티 | AI 시스템 | Behavior Tree | 시각화 가능 |
|--------|----------|---------------|------------|
| **Player (vs Boss)** | PlayerAI (규칙 기반) | ❌ | ✅ (Decision Tree) |
| **Boss** | FSM (상태 머신) | ❌ | ❌ (FSM이라 안됨) |
| **PvP Player 1** | PvPAI (규칙 기반) | ❌ | ✅ (Decision Tree) |
| **PvP Player 2** | PvPAI (규칙 기반) | ❌ | ✅ (Decision Tree) |

## 💡 해결 방법

### 옵션 1: Boss FSM 상태 시각화 (권장 ⭐)

Boss의 FSM 상태를 시각화하는 새로운 visualizer 만들기:

**구현 개요:**
```python
class BossFSMVisualizer:
    """Boss FSM 상태를 시각화"""

    def __init__(self, ax, boss):
        self.states = {
            'Idle': (5, 8),
            'Approach': (5, 6.5),
            'Telegraphing': (5, 5),
            'Attacking': (5, 3.5),
            'Recovering': (5, 2)
        }
        # 현재 상태를 큰 노드로 강조

    def update(self):
        current_state = self.boss.state.value
        # 해당 상태 노드를 Gold로 하이라이트
```

**장점:**
- ✅ 현재 Boss 코드 수정 불필요
- ✅ FSM 상태 전환을 명확히 볼 수 있음
- ✅ 구현 간단 (약 100줄)
- ✅ 기존 시각화 시스템과 호환

**예상 결과:**
```
┌──────────────────────────────────────┐
│  Boss FSM State                      │
│                                      │
│       [Idle]                         │
│         ↓                            │
│       [Approach]                     │
│         ↓                            │
│     🟡[Telegraphing]  ← 현재 상태     │
│         ↓                            │
│       [Attacking]                    │
│         ↓                            │
│       [Recovering]                   │
│                                      │
│  Current: Telegraphing               │
│  Phase: 2                            │
│  Next Attack: Heavy Strike           │
└──────────────────────────────────────┘
```

### 옵션 2: Boss에 Decision Tracking 추가 (중간)

Boss를 Player AI처럼 decision tracking 지원:

```python
# soulslike_boss.py 수정
class SoulslikeBoss:
    def __init__(self, ...):
        # Decision tracking 추가
        self.decision_nodes = {}
        self.active_decision_path = []
        self.decision_details = {}

    def update(self, delta_time):
        # 결정 추적
        self.decision_nodes['check_distance'] = 'active'
        if self.distance_to_target < 150:
            self.active_decision_path = ['check_distance', 'telegraph_attack']
            self.decision_nodes['telegraph_attack'] = 'active'
        # ...
```

**장점:**
- ✅ `AIDecisionVisualizer` 재사용 가능
- ✅ Player AI와 일관된 인터페이스

**단점:**
- ❌ Boss 코드 수정 필요 (약 50줄)
- ❌ FSM 로직에 tracking 코드 추가

### 옵션 3: Boss를 BT 기반으로 재구현 (비추천)

Boss AI를 Behavior Tree로 완전히 재작성:

**단점:**
- ❌❌ Boss AI 전체 재작성 필요
- ❌❌ 기존 FSM 로직 폐기
- ❌❌ 작업량 막대 (수백 줄)
- ❌❌ 기존 Boss 동작 변경 위험

## 🚀 임시 해결책 (현재 적용됨)

Boss 패널에 "No Behavior Tree" 대신 유용한 정보 표시:

```python
# 현재 boss_visualizer_with_ai.py에서
if boss_bt_root is None:
    self.ax_boss_bt.text(0.5, 0.5,
        f"{boss_name}\n(FSM-based, not Behavior Tree)",
        ha='center', va='center', fontsize=12, color='gray')
```

## 📝 요약

| 항목 | 설명 |
|------|------|
| **문제** | Boss가 Behavior Tree를 사용하지 않음 (FSM 기반) |
| **원인** | `boss.bt_root` 속성이 없음 |
| **영향** | Boss AI 패널에 "No Behavior Tree" 표시됨 |
| **해결** | 옵션 1 (FSM 시각화) 또는 옵션 2 (Decision Tracking) 권장 |

## 🔧 다음 단계

Boss FSM 시각화를 구현하려면:

1. `boss_fsm_visualizer.py` 생성
2. `BossFSMVisualizer` 클래스 구현
3. `boss_visualizer_with_ai.py`에서 사용
4. Boss 상태 전환을 실시간으로 볼 수 있음!

원하시면 구현해드릴 수 있습니다!
