# Advanced Balance Simulation Tools

소울라이크 전투 시뮬레이터를 위한 고급 밸런스 분석 및 최적화 도구입니다.

## 새로운 기능

### 1. Interactive Web Dashboard (인터랙티브 웹 대시보드)

실시간으로 밸런스를 분석하고 시각화하는 웹 기반 대시보드입니다.

**특징:**
- 승률 히트맵 (캐릭터 x 보스 매트릭스)
- 캐릭터 순위 차트
- 보스 난이도 분석
- 승률 분포 히스토그램
- 상세 통계 테이블
- 실시간 시뮬레이션 진행률 표시

**실행 방법:**
```bash
python interactive_dashboard.py
```

브라우저에서 `http://127.0.0.1:8050` 접속

**필요 라이브러리:**
```bash
pip install dash plotly pandas numpy
```

**사용법:**
1. 테스트할 캐릭터 선택 (또는 "All Characters")
2. 테스트할 보스 선택 (또는 "All Bosses")
3. 시뮬레이션 횟수 설정 (5-200)
4. AI 스킬 레벨 조정 (50%-99%)
5. "Start Simulation" 버튼 클릭
6. 실시간으로 업데이트되는 차트 확인

**대시보드 패널:**
- **Win Rate Matrix**: 캐릭터별 보스별 승률을 색상으로 표시
  - 녹색: 높은 승률 (70%+)
  - 노란색: 보통 승률 (40-70%)
  - 빨간색: 낮은 승률 (<40%)

- **Character Rankings**: 평균 승률로 캐릭터 순위 표시
  - 목표 승률 60% 라인 표시

- **Boss Difficulty**: 보스 난이도 점수 (100 - 평균 승률)
  - 목표 난이도 40% 라인 표시

- **Win Rate Distribution**: 모든 매치업의 승률 분포
  - 목표 범위 50-70% 강조 표시

---

### 2. Monte Carlo Balance Simulator (몬테카를로 밸런스 시뮬레이터)

자동으로 최적의 보스 스탯을 찾아주는 최적화 도구입니다.

**특징:**
- 랜덤 서치 알고리즘
- Simulated Annealing 알고리즘 (더 정교함)
- 목표 승률 자동 달성
- 스탯 변경 추천
- 캐릭터별 승률 분석

**실행 방법:**

**단일 보스 최적화:**
```python
from monte_carlo_balancer import MonteCarloBalancer

balancer = MonteCarloBalancer(target_win_rate=0.60, verbose=True)

# Random Search
best_result, all_results = balancer.random_search(
    monster_id="cursed_knight",
    num_iterations=50,
    num_battles_per_matchup=20,
    ai_skill=0.85
)

# Get base stats
base_stats = balancer.stat_db.get_monster("cursed_knight")
balancer.print_result(best_result, base_stats)
```

**Simulated Annealing (더 좋은 결과):**
```python
best_result, all_results = balancer.simulated_annealing(
    monster_id="cursed_knight",
    num_iterations=100,
    num_battles_per_matchup=20,
    ai_skill=0.85,
    initial_temp=100.0,
    cooling_rate=0.95
)
```

**알고리즘 비교:**

| 알고리즘 | 속도 | 정확도 | 추천 용도 |
|---------|------|--------|----------|
| Random Search | 빠름 | 보통 | 빠른 테스트, 초기 조정 |
| Simulated Annealing | 느림 | 높음 | 최종 밸런스 조정 |

**출력 예시:**
```
OPTIMIZATION RESULT: cursed_knight
================================================================================

TARGET WIN RATE: 60.0%
ACHIEVED WIN RATE: 61.2%
WIN RATE RANGE: 45.3% - 78.9%
STANDARD DEVIATION: 12.4%
SCORE: 15.67

RECOMMENDED STAT CHANGES:
--------------------------------------------------------------------------------
Max Health:           1400 ->   1650  (+250)
Attack Damage:          60 ->     68  (+8)
Defense:                60 ->     72  (+12)
Move Speed:             65 ->     62  (-3)
Phase 2 Speed Mult:   1.20 ->   1.35  (+0.15)
Phase 2 Damage Mult:  1.20 ->   1.40  (+0.20)
Phase 3 Speed Mult:   1.30 ->   1.45  (+0.15)
Phase 3 Damage Mult:  1.60 ->   1.75  (+0.15)
```

**파라미터 설명:**

- `target_win_rate`: 목표 평균 승률 (0.0-1.0)
- `num_iterations`: 테스트할 랜덤 설정 개수 (권장: 50-200)
- `num_battles_per_matchup`: 캐릭터당 전투 횟수 (권장: 20-30)
- `ai_skill`: AI 실력 레벨 (0.5-0.99)
- `search_ranges`: 스탯 변경 범위 (기본값 사용 권장)

---

### 3. Batch Optimizer (배치 최적화 도구)

모든 보스를 한번에 최적화하는 도구입니다.

**특징:**
- 5개 메인 보스 동시 최적화
- 종합 요약 리포트
- CSV 파일로 추천사항 내보내기
- 시각화 차트 자동 생성

**실행 방법:**
```bash
python batch_optimizer.py
```

또는 스크립트에서:
```python
from batch_optimizer import BatchOptimizer

optimizer = BatchOptimizer(target_win_rate=0.60, verbose=True)

# 모든 보스 최적화
results = optimizer.optimize_all_bosses(
    method="random",  # or "annealing"
    num_iterations=50,
    num_battles_per_matchup=20,
    ai_skill=0.85
)

# 요약 출력
optimizer.print_optimization_summary(results)

# CSV로 내보내기
optimizer.export_recommendations_to_csv(results, "my_recommendations.csv")

# 시각화
optimizer.visualize_results(results, save_path="logs/my_balance.png")

# 상세 결과
optimizer.print_detailed_results(results)
```

**출력 파일:**
- `logs/balance_recommendations.csv`: 스탯 변경 추천사항
- `logs/balance_optimization.png`: 4개 차트 시각화

**시각화 차트:**
1. **Win Rate vs Target**: 각 보스의 달성 승률 vs 목표
2. **Win Rate Variability**: 캐릭터별 승률 편차 (에러바)
3. **Win Rate Balance**: 승률 표준편차 (낮을수록 균형잡힘)
4. **Character vs Boss Matrix**: 히트맵

---

## 권장 워크플로우

### 1단계: 현재 상태 분석
```bash
# 웹 대시보드로 현재 밸런스 확인
python interactive_dashboard.py
```

### 2단계: 문제 보스 식별
- 대시보드에서 평균 승률이 목표(60%)에서 크게 벗어난 보스 확인
- 캐릭터별 승률 편차가 큰 보스 확인

### 3단계: 단일 보스 최적화 (테스트)
```python
from monte_carlo_balancer import MonteCarloBalancer

balancer = MonteCarloBalancer(target_win_rate=0.60)

# 빠른 테스트
best, all_results = balancer.random_search(
    monster_id="fire_dragon",
    num_iterations=20,
    num_battles_per_matchup=10
)
```

### 4단계: 전체 보스 최적화 (프로덕션)
```python
from batch_optimizer import BatchOptimizer

optimizer = BatchOptimizer(target_win_rate=0.60)

results = optimizer.optimize_all_bosses(
    method="annealing",  # 더 정확한 결과
    num_iterations=100,
    num_battles_per_matchup=30
)

optimizer.export_recommendations_to_csv(results)
optimizer.visualize_results(results, "logs/final_balance.png")
```

### 5단계: CSV 파일에 적용
- `logs/balance_recommendations.csv` 확인
- `data/monster_stats.csv`에 권장 스탯 적용

### 6단계: 검증
```bash
# 대시보드로 변경사항 확인
python interactive_dashboard.py
```

---

## 성능 최적화 팁

### 빠른 테스트용 설정
```python
num_iterations=10-20
num_battles_per_matchup=5-10
method="random"
```
**시간**: 보스당 약 1-2분

### 균형잡힌 설정 (권장)
```python
num_iterations=50
num_battles_per_matchup=20
method="random" or "annealing"
```
**시간**: 보스당 약 5-10분

### 프로덕션 설정 (최고 정확도)
```python
num_iterations=100-200
num_battles_per_matchup=30-50
method="annealing"
```
**시간**: 보스당 약 15-30분

---

## 출력 파일 구조

### 대시보드 결과
저장되지 않음 (웹 브라우저에서만 확인)

### Monte Carlo 결과
- `logs/monte_carlo_{boss_id}.csv`: 모든 테스트 설정과 점수

### 배치 최적화 결과
- `logs/balance_recommendations.csv`: 최종 추천사항
- `logs/balance_optimization.png`: 시각화 차트

---

## 고급 사용법

### 커스텀 검색 범위 설정
```python
custom_ranges = {
    'max_health': (-1000, 1000),      # HP 범위
    'attack_damage': (-50, 50),       # 공격력 범위
    'defense': (-60, 60),             # 방어력 범위
    'move_speed': (-30, 30),          # 속도 범위
    'phase2_speed_mult': (-0.5, 0.5), # Phase 2 속도 배율
    'phase2_damage_mult': (-0.6, 0.6),# Phase 2 데미지 배율
    'phase3_speed_mult': (-0.5, 0.5), # Phase 3 속도 배율
    'phase3_damage_mult': (-0.6, 0.6),# Phase 3 데미지 배율
}

best, all_results = balancer.random_search(
    monster_id="ancient_golem",
    search_ranges=custom_ranges
)
```

### 특정 캐릭터만 테스트
```python
selected_characters = ["default_hunter", "aggressive_warrior", "tank"]

best, all_results = balancer.random_search(
    monster_id="cursed_knight",
    characters=selected_characters
)
```

---

## 트러블슈팅

### Q: 대시보드가 실행되지 않아요
A: 필요한 라이브러리 설치 확인
```bash
pip install dash plotly pandas numpy
```

### Q: 최적화가 너무 오래 걸려요
A: 파라미터 줄이기
```python
num_iterations=10      # 50에서 10으로
num_battles_per_matchup=5  # 20에서 5로
```

### Q: 결과가 만족스럽지 않아요
A: Simulated Annealing 사용 + 반복 횟수 증가
```python
method="annealing"
num_iterations=200
num_battles_per_matchup=50
```

### Q: 메모리 부족 오류가 나요
A: 배치 사이즈 줄이기 - 보스를 하나씩 최적화
```python
# 전체 대신
results = optimizer.optimize_all_bosses()

# 하나씩
for boss_id in ["cursed_knight", "fire_dragon"]:
    best, _ = balancer.random_search(monster_id=boss_id)
```

---

## 이론적 배경

### Monte Carlo Method
랜덤 샘플링을 사용하여 최적해를 찾는 방법입니다. 모든 가능한 조합을 테스트하는 것은 불가능하므로, 랜덤하게 샘플링하여 좋은 해를 찾습니다.

### Simulated Annealing
물리학의 담금질(annealing) 과정에서 영감을 받은 최적화 알고리즘입니다.
- 초기에는 큰 변화를 허용 (탐색)
- 시간이 지나면서 작은 변화만 허용 (수렴)
- 지역 최적해에 빠지는 것을 방지

### Scoring Function
밸런스 점수는 다음 요소들로 계산됩니다:
- **평균 승률 차이**: |실제 - 목표|² (가중치: 1.0)
- **승률 분산**: std² (가중치: 0.5)
- **승률 범위**: max - min (가중치: 0.3)
- **극단값 페널티**: 0% 또는 100% 승률시 큰 페널티

**낮을수록 좋은 밸런스!**

---

## 라이선스

MIT License

---

## 작성자

게임 AI 프로그래밍 포트폴리오 프로젝트 - 고급 밸런스 도구
