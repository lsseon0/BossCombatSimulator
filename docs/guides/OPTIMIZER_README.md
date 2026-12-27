# 캐릭터 & 장비 최적화 도구

같은 AI 숙련도에서 각 캐릭터의 최적 장비 조합을 찾고, 모든 캐릭터를 비교하는 도구입니다.

## 사용 방법

### 메뉴 기반 인터페이스 (추천)

```bash
python character_optimizer_menu.py
```

대화형 메뉴에서 다음 기능을 선택할 수 있습니다:

**1. 단일 캐릭터 최적화**
- 하나의 캐릭터를 선택하고, 특정 보스에 대해 모든 장비 조합을 테스트
- 각 무기 + 방어구 조합의 승률, 평균 체력, 처치 시간 등을 분석
- 최적의 장비 조합을 찾아줍니다

**2. 전체 캐릭터 비교**
- 모든 캐릭터를 같은 보스에 대해 테스트
- 각 캐릭터는 자신에게 최적인 장비를 착용
- 동일한 AI 숙련도(예: 85%)로 공정하게 비교
- 순위표로 어떤 캐릭터가 가장 강한지 확인

**3. 빠른 비교 (기본 설정)**
- 기본 설정으로 빠르게 테스트
- 보스: Cursed Knight
- AI 숙련도: 85%
- 전투 횟수: 10회 (빠른 테스트용)

### 직접 코드 사용

#### 예제 1: 단일 캐릭터 최적화

```python
from equipment_optimizer import EquipmentOptimizer

optimizer = EquipmentOptimizer()

# Hunter 캐릭터의 최적 장비 찾기
best_result, all_results = optimizer.find_best_equipment(
    character_id="default_hunter",
    monster_id="cursed_knight",
    ai_skill=0.85,  # 85% AI 숙련도
    num_battles_per_setup=20,  # 각 장비 조합당 20회 테스트
    show_progress=True
)

# 결과 출력
optimizer.print_optimization_results(best_result, all_results, show_top_n=5)
```

#### 예제 2: 전체 캐릭터 비교

```python
from equipment_optimizer import CharacterComparator

comparator = CharacterComparator()

# 모든 캐릭터를 같은 조건으로 비교
character_results = comparator.compare_all_characters(
    monster_id="cursed_knight",
    ai_skill=0.85,  # 모든 캐릭터 85% 숙련도
    num_battles_per_setup=20,
    show_progress=True
)

# 순위표 출력
comparator.print_character_comparison(character_results)
```

## 출력 정보

### 최적화 결과
- **Win Rate**: 승률 (%)
- **Avg HP Left**: 승리 시 남은 평균 체력 (%)
- **Avg Kill Time**: 평균 처치 시간 (초)
- **Avg Attacks**: 평균 공격 횟수
- **Overall Score**: 종합 점수 (승률 70% + 남은 체력 20% + 처치 속도 10%)

### 캐릭터 비교 순위표
- 각 캐릭터의 최적 장비 조합
- 승률과 종합 점수로 정렬
- 상위 3명의 상세 통계

## 점수 계산 방식

종합 점수는 다음과 같이 계산됩니다:

```
Score = (Win Rate × 0.7) + (Avg HP Left / 100 × 0.2) + (Speed Bonus × 0.1)
```

- **승률이 가장 중요** (70%)
- 남은 체력이 높을수록 좋음 (20%)
- 빠른 처치 시간 보너스 (10%)

## 예제 결과 해석

```
Rank  Character           Best Weapon              Best Armor            Win%  Score
----------------------------------------------------------------------------------------------------
1     Master              No Weapon                No Armor            100.0% 70.238
2     Hunter              Swift Hunter Bow         Hunter's Precision Set100.0% 70.235
3     Tank                Fortress Mace            Fortress Bulwark Set100.0% 70.184
```

이 결과는:
1. **Master**가 장비 없이도 가장 강력함 (100% 승률, 최고 점수)
2. **Hunter**는 Swift Hunter Bow + Hunter's Precision Set이 최적
3. **Tank**는 Fortress Mace + Fortress Bulwark Set이 최적

## 팁

### 테스트 횟수 선택
- **10-20회**: 빠른 테스트, 대략적인 경향 파악
- **50-100회**: 정확한 결과, 신뢰도 높음 (시간 소요)

### AI 숙련도 설정
- **0.5 (50%)**: 초보 플레이어
- **0.7 (70%)**: 중급 플레이어
- **0.85 (85%)**: 숙련 플레이어 (추천)
- **0.95 (95%)**: 전문가 수준

### 보스 선택
- **tutorial_dummy**: 연습용 (쉬움)
- **cursed_knight**: 균형잡힌 보스 (추천)
- **fire_dragon**: 공격적인 보스
- **shadow_demon**: 빠른 보스
- **ice_titan**: 탱키한 보스

## 결과 저장

프로그램 실행 후 CSV 저장 옵션을 선택하면:
- `logs/` 폴더에 자동 저장
- 파일명: `combat_log_YYYYMMDD_HHMMSS.csv`
- 모든 전투의 상세 기록 포함

## 시스템 요구사항

- Python 3.7+
- 필요한 모듈: matplotlib, csv, dataclasses, typing

## 주의사항

- 전체 캐릭터 비교는 시간이 걸릴 수 있습니다 (예상 시간 표시)
- 장비 조합이 많은 캐릭터는 테스트 시간이 더 오래 걸립니다
- 빠른 테스트를 원하면 `num_battles_per_setup`을 낮게 설정하세요
