# Main Menu AI Visualization Update

## 변경 사항

### 🎯 새로운 기능: AI 시각화 통합

main_menu.py가 업데이트되어 이제 **AI 결정 트리 시각화**가 통합되었습니다!

### 📂 수정된 파일

- **main_menu.py** (lines 5-18, 217-271, 385-467)
  - `EnhancedPvPVisualizer` import 추가
  - `EnhancedBossVisualizer` import 추가
  - PvE 모드에서 AI 시각화 옵션 추가
  - PvP 모드에서 AI 시각화 옵션 추가

## 사용 방법

### 1. PvE Visualization Mode (플레이어 vs Boss)

```bash
python main_menu.py
```

선택 순서:
1. **Mode**: `1` (PvE VISUALIZATION)
2. **Character**: 원하는 클래스 선택
3. **Weapon**: 무기 선택
4. **Armor**: 방어구 선택
5. **Boss**: 보스 선택
6. **AI Skill**: AI 실력 선택
7. **🆕 AI Visualization**: `y` (Show AI Decision Tree?)

#### 시각화 구성 (AI 활성화 시)
```
┌─────────────────────────────────────────┐
│     Combat Arena (전투 화면)            │
│  • Boss (빨간 원)                       │
│  • Player (파란 원)                     │
│  • 텔레그래프 링 (Boss 공격 예고)       │
├─────────────────────────────────────────┤
│     Stats Panel (HP, 스태미나)          │
├──────────────────┬──────────────────────┤
│  Player AI       │   Boss BT            │
│  Decision Tree   │   (Behavior Tree)    │
│                  │                      │
│  🟡 [Check]      │   [Root]             │
│    ↓             │     ↓                │
│  🟢 [React]      │   🟡[Attack]         │
└──────────────────┴──────────────────────┘
```

**Player AI 노드 흐름:**
- Check Telegraph (Boss 공격 감지)
- Check Boss Vulnerable (Boss 취약 상태)
- Check Proactive Attack (선제 공격 가능?)
- Aggressive/Safe Positioning (포지셔닝)

**Boss BT 노드:**
- Selector/Sequence 노드
- Condition 노드 (거리, HP 체크)
- Action 노드 (공격, 이동)

### 2. PvP Visualization Mode (플레이어 vs 플레이어)

선택 순서:
1. **Mode**: `3` (PvP VISUALIZATION)
2. **Player 1**: 클래스, 무기, 방어구 선택
3. **Player 2**: 클래스, 무기, 방어구 선택
4. **AI Skill**: AI 실력 선택
5. **🆕 AI Visualization**: `y` (Show AI Decision Trees?)

#### 시각화 구성 (AI 활성화 시)
```
┌─────────────────────────────────────────┐
│     Combat Arena                        │
│  • Player 1 (파란 원)                   │
│  • Player 2 (빨간 원)                   │
├─────────────────────────────────────────┤
│     Stats Panel                         │
│  (양쪽 HP, 스태미나, 통계)              │
├──────────────────┬──────────────────────┤
│  Player 1 AI     │   Player 2 AI        │
│  Decision Tree   │   Decision Tree      │
│                  │                      │
│  🟡 [Attack?]    │   🔴 [Attack?]       │
│    ↓             │                      │
│  🟢 [Initiate]   │   🟡 [Space]         │
└──────────────────┴──────────────────────┘
```

**PvP AI 노드 흐름 (양쪽):**
- Check Opponent Attack (상대 공격 중?)
- Check Opponent Vulnerable (상대 취약?)
- Check Should Attack (공격 타이밍?)
- Manage Spacing (간격 조절)

## 색상 코드

### 노드 상태
- 🟡 **Gold**: 현재 실행 중
- 🟢 **Green**: 조건 성공/통과
- 🔴 **Red**: 조건 실패
- ⚪ **Gray**: 아직 평가 안됨
- 🟣 **Magenta**: 상태에 의해 차단됨

### 전투 상태
- **Yellow Ring**: Attacking
- **Cyan Ring**: Dodging
- **Green Ring**: Parrying
- **Purple Ring**: Stunned
- **Gray Ring**: Recovering

## 기능 비교

| 기능 | 기본 Visualizer | Enhanced AI Visualizer |
|------|----------------|------------------------|
| 전투 화면 | ✅ | ✅ |
| HP/스태미나 | ✅ | ✅ |
| 상태 표시 | ✅ | ✅ |
| **Player AI Tree** | ❌ | ✅ |
| **Boss BT Tree** | ❌ | ✅ |
| **실시간 노드 하이라이트** | ❌ | ✅ |
| **결정 경로 추적** | ❌ | ✅ |
| **조건 상세 정보** | ❌ | ✅ |

## 성능

- **프레임레이트**: 30-60 FPS (AI 시각화 활성화 시)
- **프레임레이트**: 60 FPS (기본 모드)
- **메모리**: AI 시각화 추가 시 약 +50MB

## 예제 실행

### 빠른 PvP 테스트 (AI 시각화 포함)
```bash
# Hunter vs Warrior, AI 시각화 활성화
python test_menu_with_ai.py
```

### 빠른 Boss 테스트 (AI 시각화 포함)
```bash
# Hunter vs Cursed Knight, AI 시각화 활성화
python test_menu_with_ai.py boss
```

### 일반 메뉴 실행
```bash
python main_menu.py
# 그런 다음 대화형으로 선택
```

## 디버깅 정보

### AI 결정 추적 확인
전투 중 콘솔에 AI 결정이 출력됩니다:
```
[Time 5.0s] Frame 300
  P1: HP=280 Stamina=75 State=Idle
  P2: HP=260 Stamina=60 State=Attacking
  P1 Decision: react_to_attack
  P2 Decision: initiate_attack
```

### 시각화가 보이지 않을 때
1. **networkx 설치 확인**:
   ```bash
   pip install networkx
   ```

2. **matplotlib 백엔드**:
   ```python
   import matplotlib
   matplotlib.use('TkAgg')
   ```

3. **창이 뒤에 숨어있을 수 있음**: Alt+Tab으로 확인

## 향후 개선 계획

- [ ] 키보드 단축키로 AI 시각화 ON/OFF 토글
- [ ] 슬로우 모션 모드 (결정 과정 자세히 관찰)
- [ ] 결정 통계 오버레이 (각 노드 선택 빈도)
- [ ] 리플레이 모드 (전투 후 결정 과정 재생)
- [ ] 멀티 윈도우 모드 (전투 창과 AI 창 분리)

## 문제 해결

### Q: AI 노드가 너무 작아서 안 보여요
**A**: 창 크기를 최대화하거나 `figsize=(18, 12)` 값을 늘리세요.

### Q: 프레임레이트가 너무 낮아요
**A**: AI 시각화를 끄거나 (`n` 선택) `interval` 값을 늘리세요.

### Q: 노드 레이아웃이 이상해요
**A**: NetworkX의 layout 알고리즘 특성상 가끔 발생합니다. 재시작하면 개선될 수 있습니다.

## 참고 문서

- [AI_VISUALIZATION_GUIDE.md](AI_VISUALIZATION_GUIDE.md) - 전체 AI 시각화 시스템 가이드
- [pvp_visualizer_with_ai.py](pvp_visualizer_with_ai.py) - PvP AI 시각화 구현
- [boss_visualizer_with_ai.py](boss_visualizer_with_ai.py) - Boss AI 시각화 구현
- [ai_decision_visualizer.py](ai_decision_visualizer.py) - 핵심 시각화 클래스

## 라이센스

BattleSimulator_V3 프로젝트의 일부
