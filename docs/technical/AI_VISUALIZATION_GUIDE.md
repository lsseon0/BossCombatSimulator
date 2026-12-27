# AI Decision Tree Visualization Guide

## 개요

이 시스템은 **실시간 AI 의사결정 과정을 시각화**하여 전투 중 AI가 어떤 판단을 내리는지 그래픽 노드/엣지 구조로 보여줍니다.

## 주요 기능

### 1. PvP AI 결정 트리 시각화
- **대상**: PvP 전투 (플레이어 vs 플레이어)
- **시각화 내용**:
  - AI의 우선순위 기반 결정 흐름
  - 조건 체크 (상대 공격 중? 취약? 공격 가능?)
  - 실시간 액션 선택 (회피, 패리, 공격, 간격 유지)
  - 각 노드의 상태 (성공/실패/실행 중)

### 2. Boss Behavior Tree 시각화
- **대상**: Boss 전투 (플레이어 vs Boss)
- **시각화 내용**:
  - Behavior Tree의 계층 구조
  - 각 노드의 실행 상태 (Success/Failure/Running)
  - 실시간 노드 전환

### 3. Player AI 결정 트리 시각화
- **대상**: Boss 전투에서 플레이어를 제어하는 AI
- **시각화 내용**:
  - Boss 텔레그래프 감지 및 반응
  - 공격 타이밍 결정
  - 포지셔닝 전략

## 파일 구조

```
ai_decision_visualizer.py       # 핵심 시각화 클래스
├── AIDecisionVisualizer        # 규칙 기반 AI 결정 트리 시각화
└── BehaviorTreeVisualizer      # Behavior Tree 구조 시각화

pvp_visualizer_with_ai.py       # PvP 전투용 통합 시각화
└── EnhancedPvPVisualizer       # 전투 + AI 결정 (양쪽 플레이어)

boss_visualizer_with_ai.py      # Boss 전투용 통합 시각화
└── EnhancedBossVisualizer      # 전투 + Player AI + Boss BT

pvp_ai.py                       # PvP AI (decision tracking 추가)
player_ai.py                    # Player AI (decision tracking 추가)
```

## 색상 코드

### AI Decision Tree
- **🟡 Gold (Yellow)**: 현재 실행 중인 노드
- **🟢 Green**: 조건 통과 (성공)
- **🔴 Red**: 조건 실패
- **⚪ Gray**: 평가되지 않음
- **🟣 Magenta**: 상태에 의해 차단됨
- **🟠 Orange**: 액션 실행 중

### Behavior Tree
- **🟡 Gold**: Running (실행 중)
- **🟢 Green**: Success
- **🔴 Red**: Failure
- **⚪ Gray**: Inactive

## 사용 방법

### PvP 전투 시각화 실행

```python
from pvp_simulator import create_player
from pvp_ai import PvPAI
from pvp_visualizer_with_ai import EnhancedPvPVisualizer
from matplotlib.animation import FuncAnimation
import matplotlib.pyplot as plt

# 플레이어 생성
player1 = create_player("Hunter")
player2 = create_player("Warrior")

# AI 생성
ai1 = PvPAI(player1, player2, skill_level=0.85, playstyle="balanced")
ai2 = PvPAI(player2, player1, skill_level=0.85, playstyle="aggressive")

# 시각화 생성
visualizer = EnhancedPvPVisualizer(
    player1, player2, ai1, ai2,
    p1_name="Hunter",
    p2_name="Warrior"
)

# 애니메이션 루프
def update(frame):
    dt = 1/60
    current_time = frame * dt

    ai1.update(dt, current_time)
    ai2.update(dt, current_time)

    player1.update(dt)
    player2.update(dt)

    visualizer.update(current_time)

anim = FuncAnimation(visualizer.fig, update, interval=16.7)
plt.show()
```

### 테스트 실행

```bash
# PvP AI 시각화 테스트
python test_ai_viz_pvp.py
```

## 시각화 레이아웃

### PvP (3패널)
```
┌─────────────────────────────────────────┐
│     Combat Arena (전투 화면)            │
│  캐릭터, 상태, HP, 스태미나             │
├─────────────────────────────────────────┤
│     Stats Panel (통계)                  │
│  HP바, 공격/회피 카운트                │
├──────────────────┬──────────────────────┤
│  Player 1 AI     │   Player 2 AI        │
│  Decision Tree   │   Decision Tree      │
│  (결정 흐름)     │   (결정 흐름)        │
└──────────────────┴──────────────────────┘
```

### Boss Fight (3패널)
```
┌─────────────────────────────────────────┐
│     Combat Arena                        │
│  보스, 플레이어, 텔레그래프             │
├─────────────────────────────────────────┤
│     Stats Panel                         │
├──────────────────┬──────────────────────┤
│  Player AI       │   Boss BT            │
│  Decision Tree   │   Behavior Tree      │
└──────────────────┴──────────────────────┘
```

## AI 결정 추적 시스템

### PvPAI.update() 추가 속성
```python
# 매 프레임마다 업데이트됨
ai.decision_nodes = {
    'check_opponent_attack': 'active',  # or 'inactive'
    'check_opponent_vulnerable': 'inactive',
    'check_should_attack': 'inactive',
    'manage_spacing': 'active'
}

ai.active_decision_path = ['check_should_attack', 'initiate_attack']

ai.decision_details = {
    'check_should_attack': {
        'distance': '95',
        'stamina': '70',
        'cooldown': '0.8s',
        'result': True
    }
}

ai.last_decision = 'initiate_attack'
```

## 성능 최적화

- **60 FPS 목표**: `interval=16.7ms` (1000/60)
- **효율적인 그래픽 업데이트**:
  - 매 프레임마다 객체 제거/재생성 (필요한 경우만)
  - `cache_frame_data=False` 사용
  - 간단한 패치/텍스트 사용 (복잡한 그래프 X)

## 노드 구조

### PvP AI 노드
```
root
├── state_check (Can Act?)
├── reaction_timer (Reacting?)
├── check_opponent_attack (Opponent Attacking?)
│   └── react_to_attack
├── check_opponent_vulnerable (Opponent Vulnerable?)
│   └── punish_opponent
├── check_should_attack (Should Attack?)
│   └── initiate_attack
└── manage_spacing
```

### Player AI 노드 (vs Boss)
```
root
├── state_check
├── reaction_timer
├── check_telegraph (Boss Telegraph?)
│   └── react_to_telegraph
├── check_boss_vulnerable (Boss Vulnerable?)
│   └── exploit_opening
├── check_proactive_attack
│   └── proactive_attack
├── aggressive_positioning
└── maintain_distance
```

## 확장 가능성

### 추가 가능한 기능
1. **디버그 모드**: 키보드로 AI 시각화 ON/OFF
2. **슬로우 모션**: 결정 과정 상세 관찰
3. **통계 오버레이**: 결정 선택 빈도 표시
4. **리플레이 시스템**: 전투 후 결정 과정 재생
5. **미니맵 스타일**: 더 복잡한 노드 시각화

## 트러블슈팅

### NetworkX 설치
```bash
pip install networkx
```

### Matplotlib 백엔드 이슈
```python
import matplotlib
matplotlib.use('TkAgg')  # 또는 'Qt5Agg'
```

### 낮은 프레임레이트
- `camera_smoothness` 증가 (0.3-0.5)
- `interval` 증가 (33ms = 30 FPS)
- 노드 개수 줄이기

## 개발 노트

- **AI 추적 오버헤드**: 매우 낮음 (딕셔너리 업데이트만)
- **그래픽 성능**: matplotlib 기반이므로 복잡한 트리는 느려질 수 있음
- **실시간 동기화**: AI update()와 시각화가 같은 프레임에서 실행됨

## 라이센스 & 크레딧

이 시각화 시스템은 BattleSimulator_V3 프로젝트의 일부입니다.
