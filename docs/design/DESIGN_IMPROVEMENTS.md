# 디자인 개선 업데이트 - 화살표 연결 & 창 크기

## 🎯 개선 사항

사용자 요청사항:
1. **화살표 연결**: 노드 중심에서 중심 → 노드 외곽선에서 외곽선으로
2. **창 크기**: 너무 큼 → 1/4 수준으로 축소

---

## 1. 화살표 연결 방식 개선

### Before (문제점)
```
┌─────────┐
│  Node A │
│    ●────┼─────────────●    │
└─────────┘              │  Node B │
                         └─────────┘
```
- 화살표가 노드 중심에서 중심으로 연결
- 노드와 화살표가 겹쳐서 시인성 저하
- 노드 박스를 뚫고 지나가는 것처럼 보임

### After (개선)
```
┌─────────┐
│  Node A │─────┐
└─────────┘     │
                ↓
         ┌─────────┐
         │  Node B │
         └─────────┘
```
- 화살표가 노드의 외곽선에서 시작/종료
- 노드와 화살표가 명확히 분리
- 전문적이고 깔끔한 다이어그램

### 구현 방법

**핵심 알고리즘:** 직사각형 노드와 방향 벡터의 교점 계산

```python
def _get_node_edge_point(self, center, direction, width, height):
    """
    Calculate the point where a line from center intersects the node's edge

    Args:
        center: (x, y) 노드 중심 위치
        direction: (dx, dy) 타겟으로의 방향 벡터
        width: 노드 너비
        height: 노드 높이

    Returns:
        (x, y) 노드 외곽선의 교점
    """
    cx, cy = center
    dx, dy = direction

    # 반지름
    hw = width / 2.0
    hh = height / 2.0

    # 방향 정규화
    length = math.sqrt(dx * dx + dy * dy)
    dx /= length
    dy /= length

    # 4개 변과의 교점 검사

    # 오른쪽 변 (x = cx + hw)
    if dx > 0:
        t = hw / dx
        y = cy + t * dy
        if abs(y - cy) <= hh:
            return (cx + hw, y)

    # 왼쪽 변 (x = cx - hw)
    if dx < 0:
        t = -hw / dx
        y = cy + t * dy
        if abs(y - cy) <= hh:
            return (cx - hw, y)

    # 아래쪽 변 (y = cy + hh)
    if dy > 0:
        t = hh / dy
        x = cx + t * dx
        if abs(x - cx) <= hw:
            return (x, cy + hh)

    # 위쪽 변 (y = cy - hh)
    if dy < 0:
        t = -hh / dy
        x = cx + t * dx
        if abs(x - cx) <= hw:
            return (x, cy - hh)

    return center
```

**적용 코드:**

```python
def _draw_edges(self):
    """Draw edges with highlighting for active path"""
    for edge in self.graph.edges():
        source, target = edge

        center1 = self.node_positions[source]
        center2 = self.node_positions[target]

        # 노드 크기
        node_width = 2.2
        node_height = 0.8

        # 방향 벡터 계산
        dx = center2[0] - center1[0]
        dy = center2[1] - center1[1]

        # 외곽선 교점 계산
        pos1 = self._get_node_edge_point(center1, (dx, dy), node_width, node_height)
        pos2 = self._get_node_edge_point(center2, (-dx, -dy), node_width, node_height)

        # 화살표 그리기 (이제 외곽선에서 외곽선으로!)
        arrow = FancyArrowPatch(
            pos1, pos2,  # 외곽선 점들 사용
            arrowstyle='->,head_width=0.4,head_length=0.5',
            color=color,
            linewidth=4 if is_active else 2,
            ...
        )
```

**적용된 클래스:**
1. `AIDecisionVisualizer` (ai_decision_visualizer.py:205-268, 270-309)
   - Player AI와 PvP AI 시각화에 사용
   - 노드 크기: 2.2 x 0.8

2. `BehaviorTreeVisualizer` (ai_decision_visualizer.py:510-558, 573-603)
   - Boss BT 시각화에 사용
   - 노드 크기: 1.8 x 0.9

---

## 2. 창 크기 축소

### Before (너무 큼)

**SeparateAIWindow (PvE 모드):**
- 2 패널: 20x10 (가로 20인치, 세로 10인치)
- 1 패널: 14x10
- 폰트: 18pt

**DualAIWindow (PvP 모드):**
- 각 창: 12x10
- 폰트: 18pt

**문제점:**
- 화면을 너무 많이 차지
- 다른 창들과 겹침
- 전투 창 가림

### After (적정 크기)

**SeparateAIWindow:**
- 2 패널: **10x5** (50% 축소)
- 1 패널: **7x5** (50% 축소)
- 폰트: **12pt** (33% 축소)

**DualAIWindow:**
- 각 창: **6x5** (50% 축소)
- 폰트: **12pt** (33% 축소)

**개선:**
- ✅ 화면 공간 효율적 사용
- ✅ 전투 창과 함께 배치 가능
- ✅ 여전히 읽기 편한 크기
- ✅ 1/4 수준으로 축소 (면적 기준 25%)

### 변경 사항

**ai_window_visualizer.py 수정:**

```python
# SeparateAIWindow - 2 패널
# Before: figsize=(20, 10)
# After:  figsize=(10, 5)
self.fig, (self.ax_player, self.ax_boss) = plt.subplots(
    1, 2, figsize=(10, 5)
)
self.fig.suptitle('AI Decision Visualization', fontsize=12, fontweight='bold')

# SeparateAIWindow - 1 패널
# Before: figsize=(14, 10)
# After:  figsize=(7, 5)
self.fig, self.ax_player = plt.subplots(1, 1, figsize=(7, 5))
self.fig.suptitle(f'{player_name} AI Decision Visualization',
                fontsize=12, fontweight='bold')

# DualAIWindow - PvP 각 창
# Before: figsize=(12, 10)
# After:  figsize=(6, 5)
self.fig1 = plt.figure(figsize=(6, 5))
self.fig1.suptitle(f'{p1_name} AI Decision Tree',
                  fontsize=12, fontweight='bold')

self.fig2 = plt.figure(figsize=(6, 5))
self.fig2.suptitle(f'{p2_name} AI Decision Tree',
                  fontsize=12, fontweight='bold')
```

---

## 📊 크기 비교표

| 항목 | Before | After | 축소율 |
|------|--------|-------|--------|
| **PvE 2패널 (가로)** | 20" | 10" | 50% |
| **PvE 2패널 (세로)** | 10" | 5" | 50% |
| **PvE 2패널 (면적)** | 200 sq" | 50 sq" | **25%** ✅ |
| **PvE 1패널 (면적)** | 140 sq" | 35 sq" | **25%** ✅ |
| **PvP 각 창 (면적)** | 120 sq" | 30 sq" | **25%** ✅ |
| **제목 폰트** | 18pt | 12pt | 67% |

**결과:** 면적 기준 정확히 **1/4 (25%)** 수준으로 축소 완료!

---

## 🎨 시각적 비교

### 화살표 연결 개선

**Before:**
```
     [Root Node]
         ●
         │  ← 노드 중심에서 시작
         │
         ●
   [Child Node]
```

**After:**
```
   ┌────────────┐
   │ Root Node  │
   └──────┬─────┘  ← 외곽선에서 시작
          │
          ↓
   ┌────────────┐
   │ Child Node │
   └────────────┘  ← 외곽선에서 종료
```

### 창 크기 개선

**Before:**
```
┌────────────────────────────────────────────────┐
│                                                │
│                                                │
│         너무 큼! (20x10)                       │
│                                                │
│                                                │
│                                                │
└────────────────────────────────────────────────┘
```

**After:**
```
┌──────────────────────┐
│                      │
│  적정 크기 (10x5)    │
│                      │
└──────────────────────┘
```

---

## 🔧 기술적 세부사항

### 1. 외곽선 교점 계산 알고리즘

**수학적 원리:**

직사각형의 4개 변과 중심에서 출발하는 광선(ray)의 교점을 계산:

```
광선: P(t) = Center + t * Direction
직사각형 변:
  - 오른쪽: x = cx + hw
  - 왼쪽:   x = cx - hw
  - 아래:   y = cy + hh
  - 위:     y = cy - hh
```

각 변에 대해:
1. 광선 방정식을 변 방정식에 대입
2. 매개변수 t 계산
3. 교점이 변의 범위 내에 있는지 확인
4. 첫 번째 유효한 교점 반환

**시간 복잡도:** O(1) - 상수 시간
**공간 복잡도:** O(1) - 추가 메모리 없음

### 2. 창 크기 설정

**Matplotlib figsize:**
- 단위: 인치 (inch)
- DPI: 기본 100 (픽셀/인치)
- 실제 픽셀 크기 = figsize × DPI

**축소 전략:**
```python
# 가로, 세로 모두 50% 축소
# 면적 = 가로 × 세로 = 0.5 × 0.5 = 0.25 (25%)
old_width, old_height = 20, 10
new_width, new_height = 10, 5  # 각각 50%
```

**폰트 크기 조정:**
```python
# 상대적으로 덜 축소 (67%)
# 가독성 유지
old_fontsize = 18
new_fontsize = 12  # 67%
```

---

## 📁 수정된 파일

| 파일 | 변경 내용 | 라인 |
|------|-----------|------|
| `ai_decision_visualizer.py` | import math 추가 | 10 |
| `ai_decision_visualizer.py` | `_get_node_edge_point()` 추가 (AIDecisionVisualizer) | 205-268 |
| `ai_decision_visualizer.py` | `_draw_edges()` 수정 (외곽선 교점 사용) | 270-309 |
| `ai_decision_visualizer.py` | `_get_node_edge_point()` 추가 (BehaviorTreeVisualizer) | 510-558 |
| `ai_decision_visualizer.py` | `_draw_edges()` 수정 (BT용) | 573-603 |
| `ai_window_visualizer.py` | SeparateAIWindow 2패널 크기: 20x10 → 10x5 | 40-43 |
| `ai_window_visualizer.py` | SeparateAIWindow 1패널 크기: 14x10 → 7x5 | 63-65 |
| `ai_window_visualizer.py` | SeparateAIWindow Boss only: 14x10 → 7x5 | 74-76 |
| `ai_window_visualizer.py` | DualAIWindow 크기: 12x10 → 6x5 (각각) | 161-169 |
| `DESIGN_IMPROVEMENTS.md` | ✨ 신규 | 이 문서 |

---

## 🎮 사용 방법

변경 사항은 자동으로 적용됩니다:

```bash
python main_menu.py

# Mode 1 (PvE) 또는 Mode 3 (PvP) 선택
# AI Visualization: y

# 자동으로 개선된 디자인 적용!
```

**확인 사항:**
- ✅ 화살표가 노드 외곽선에서 시작/종료
- ✅ 노드와 화살표가 겹치지 않음
- ✅ 창 크기가 절반으로 축소됨
- ✅ 여전히 가독성 좋음

---

## 🧪 테스트

### 화살표 연결 테스트

```python
# 수직 연결 (위 → 아래)
center1 = (5, 8)
center2 = (5, 6)
direction = (0, -2)
# 예상: 아래쪽 변에서 시작 → 위쪽 변에서 종료

# 수평 연결 (왼쪽 → 오른쪽)
center1 = (3, 5)
center2 = (7, 5)
direction = (4, 0)
# 예상: 오른쪽 변에서 시작 → 왼쪽 변에서 종료

# 대각선 연결
center1 = (3, 8)
center2 = (7, 6)
direction = (4, -2)
# 예상: 오른쪽/아래쪽 변에서 시작 → 왼쪽/위쪽 변에서 종료
```

### 창 크기 테스트

```bash
python main_menu.py
# Mode 1, AI Viz: y
# → AI 창이 전투 창 옆에 깔끔하게 배치되는지 확인
```

---

## 💡 장점 정리

### 화살표 연결 개선
- ✅ **전문적인 외관**: 다이어그램 표준에 부합
- ✅ **명확한 관계**: 노드 간 연결이 분명함
- ✅ **시인성 향상**: 노드와 화살표가 겹치지 않음
- ✅ **유지보수성**: 노드 크기 변경해도 자동 적응

### 창 크기 축소
- ✅ **공간 효율**: 화면 공간 75% 절약
- ✅ **멀티 윈도우**: 전투 창과 동시 시청 가능
- ✅ **가독성 유지**: 여전히 읽기 편한 크기
- ✅ **성능 향상**: 렌더링 부담 감소

---

## 📝 참고 문서

- [PERFORMANCE_OPTIMIZATION.md](PERFORMANCE_OPTIMIZATION.md) - 성능 최적화
- [SEPARATE_WINDOW_UPDATE.md](SEPARATE_WINDOW_UPDATE.md) - 독립 창 구조
- [AI_VISUALIZATION_GUIDE.md](AI_VISUALIZATION_GUIDE.md) - AI 시각화 가이드

---

## 🎉 완료!

**모든 디자인 개선 완료:**
1. ✅ 화살표 외곽선 연결
2. ✅ 창 크기 1/4 축소 (면적 기준 25%)

**결과:**
- 더 깔끔하고 전문적인 시각화
- 효율적인 화면 공간 사용
- 유지보수 가능한 코드
- 자동 적응 알고리즘

이제 **보기 좋고**, **사용하기 편하고**, **성능 좋은** 시각화 시스템 완성! 🚀
