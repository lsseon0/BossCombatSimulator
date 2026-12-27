# AI 노드 크기 확대 & Boss FSM 시각화 업데이트

## 🔧 업데이트 내용

### 1. ✨ AI 노드 크기 확대

**문제**: 시각화 트리 노드가 너무 작아서 잘 안 보임

**해결**: 모든 노드 크기와 폰트 크기 증가

#### 변경 사항

**AIDecisionVisualizer (ai_decision_visualizer.py)**

| 항목 | 이전 | 이후 | 증가율 |
|------|------|------|--------|
| **노드 너비** | 1.3-1.5 | 2.0-2.2 | +50% |
| **노드 높이** | 0.5 | 0.8 | +60% |
| **폰트 크기** | 7-8pt | 10-11pt | +40% |
| **테두리 두께** | 1-3px | 2-4px | +33% |

**Info Panel**
| 항목 | 이전 | 이후 |
|------|------|------|
| **패널 너비** | 4.0 | 5.5 |
| **패널 높이** | 1.5 | 2.0 |
| **폰트 크기** | 6-8pt | 8-10pt |

**BehaviorTreeVisualizer**
| 항목 | 이전 | 이후 |
|------|------|------|
| **노드 너비** | 1.2 | 1.8 |
| **노드 높이** | 0.6 | 0.9 |
| **폰트 크기** | 7pt | 10pt |

#### 시각적 개선

**Before:**
```
┌────────┐     작은 노드, 작은 글씨
│ Check? │     ← 보기 어려움
└────────┘
```

**After:**
```
┌──────────────┐    큰 노드, 큰 글씨
│   Check?     │    ← 훨씬 보기 쉬움!
└──────────────┘
```

### 2. 🎯 Boss FSM 상태 시각화 추가

**문제**: Boss가 Behavior Tree를 사용하지 않아서 "No Behavior Tree" 메시지만 표시됨

**해결**: Boss FSM (Finite State Machine) 상태를 시각화

#### 새로운 Boss AI 패널

```
┌───────────────────────────────────────┐
│      Boss FSM State                   │
│   (Finite State Machine)              │
│                                       │
│         [Idle]                        │
│           ↓                           │
│         [Approach]                    │
│           ↓                           │
│     🟡[Telegraphing] ← 현재 상태!     │
│           ↓                           │
│         [Attacking]                   │
│           ↓                           │
│         [Recovering]                  │
│                                       │
│   Current State: Telegraphing         │
│   Phase: 2                            │
│   Telegraph: HIGH                     │
└───────────────────────────────────────┘
```

#### 기능

**실시간 상태 표시:**
- ✅ 현재 Boss 상태를 Gold로 강조
- ✅ 비활성 상태는 Gray로 표시
- ✅ 상태 전환 화살표 표시
- ✅ Phase 정보 표시
- ✅ Telegraph 정보 표시 (있을 경우)

**색상 코드:**
- 🟡 **Gold**: 현재 활성 상태
- ⚫ **Dark Gray**: 비활성 상태
- ⚪ **White**: 활성 상태의 테두리/화살표
- 🔵 **Cyan**: Phase 정보
- 🟠 **Orange**: Telegraph 정보

### 3. 📊 전체 레이아웃 개선

**PvE Mode (Boss Fight):**
```
┌─────────────────────────────────────────┐
│     Combat Arena                        │
│  Boss vs Player 전투 화면               │
├─────────────────────────────────────────┤
│     Stats Panel                         │
│  HP, 스태미나, 통계                     │
├──────────────────┬──────────────────────┤
│  Player AI       │   Boss FSM           │
│  Decision Tree   │   State Machine      │
│  (큰 노드!)      │   (새로운 시각화!)   │
│                  │                      │
│  🟡[Check Boss]  │   🟡[Telegraphing]   │
│    ↓             │        ↓             │
│  🟢[React]       │   [Attacking]        │
└──────────────────┴──────────────────────┘
```

## 🚀 사용 방법

### 실행
```bash
python main_menu.py
```

### 선택
1. **Mode 1** (PvE Visualization)
2. 캐릭터, 무기, 방어구 선택
3. **Show AI Decision Tree?** → `y`

### 결과
- **Player AI 패널 (왼쪽)**: 큰 노드로 플레이어 결정 표시
- **Boss FSM 패널 (오른쪽)**: Boss의 현재 상태를 큰 노드로 표시

## 📁 수정된 파일

| 파일 | 변경 사항 | 라인 수 |
|------|-----------|---------|
| `ai_decision_visualizer.py` | 노드 크기 확대 | 267-293, 300-335, 481-503 |
| `boss_visualizer_with_ai.py` | Boss FSM 시각화 추가 | 145-167, 201-202, 368-475 |
| `BOSS_AI_TREE_EXPLANATION.md` | 설명 문서 추가 | 전체 신규 |
| `NODE_SIZE_UPDATE.md` | 업데이트 문서 | 전체 신규 |

## 🎨 시각적 비교

### 노드 크기 비교

**이전 (작음):**
- 노드 너비: 1.3-1.5 유닛
- 폰트: 7-8pt
- 읽기 어려움 😞

**이후 (큼):**
- 노드 너비: 2.0-2.2 유닛 ⬆️ +50%
- 폰트: 10-11pt ⬆️ +40%
- 읽기 쉬움 😊

### Boss AI 패널 비교

**이전:**
```
┌──────────────────┐
│      Boss        │
│ (No Behavior     │
│      Tree)       │
└──────────────────┘
```
무의미한 메시지만 표시 😞

**이후:**
```
┌──────────────────┐
│  Boss FSM State  │
│                  │
│    [Idle]        │
│      ↓           │
│  🟡[Attacking]   │
│      ↓           │
│  [Recovering]    │
│                  │
│ State: Attacking │
│ Phase: 2         │
└──────────────────┘
```
유용한 정보 표시! 😊

## ✅ 테스트 확인

```bash
# Import 테스트
python quick_test_ai_menu.py

# 실제 실행
python main_menu.py
# → Mode 1 선택
# → AI Visualization: y
# → 큰 노드 + Boss FSM 시각화 확인!
```

## 💡 추가 설명

### Boss가 BT를 사용하지 않는 이유

Boss는 **FSM (Finite State Machine)** 기반으로 구현되어 있습니다:
- `soulslike_boss.py`: FSM 상태 전환
- `bt_root` 속성이 없음
- 따라서 BehaviorTreeVisualizer를 사용할 수 없음

**해결책**: Boss FSM 상태를 직접 시각화!

### FSM vs Behavior Tree

| 특성 | FSM | Behavior Tree |
|------|-----|---------------|
| **구조** | 선형 상태 전환 | 계층적 트리 |
| **복잡도** | 간단 | 복잡 |
| **재사용성** | 낮음 | 높음 |
| **Boss에 사용** | ✅ | ❌ |
| **Player AI에 사용** | ❌ | ❌ (규칙 기반) |

## 🎯 결과

✅ **노드 크기 50% 증가** - 훨씬 보기 쉬워짐
✅ **Boss FSM 시각화 추가** - 유용한 정보 표시
✅ **일관된 UI** - Player AI와 Boss AI 모두 시각화
✅ **실시간 업데이트** - 상태 변화를 즉시 반영

## 📝 참고 문서

- [BOSS_AI_TREE_EXPLANATION.md](BOSS_AI_TREE_EXPLANATION.md) - Boss AI 트리가 안 나오는 이유 상세 설명
- [AI_VISUALIZATION_GUIDE.md](AI_VISUALIZATION_GUIDE.md) - 전체 AI 시각화 가이드
- [MAIN_MENU_AI_UPDATE.md](MAIN_MENU_AI_UPDATE.md) - 메인 메뉴 통합 가이드

---

**업데이트 완료! 🎉**

이제 `python main_menu.py`를 실행하면 **큰 노드**와 **Boss FSM 시각화**를 볼 수 있습니다!
