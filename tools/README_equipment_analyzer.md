# Equipment vs Bosses Analyzer

클래스별 장비 조합을 여러 보스에 대해 분석하는 도구입니다.

## 기능

- **다중 보스 테스트**: 한 클래스의 모든 장비 조합을 여러 보스에 대해 동시 테스트
- **보스별 최적 장비 추천**: 각 보스에 대한 최고 승률 장비 조합 추천
- **범용 장비 분석**: 여러 보스에 대해 평균적으로 좋은 성능을 보이는 장비 찾기
- **결과 저장**: CSV 파일과 히트맵 이미지로 결과 저장

## 사용 방법

### 대화형 메뉴 실행

```bash
cd FSMTest
python tools/equipment_vs_bosses_analyzer.py
```

### 단계별 선택

1. **캐릭터 선택**: 10개 클래스 중 선택
   - Hunter, Warrior, Knight, Rogue, Berserker, Master, Tank, Glass Cannon, Speedster, Parry Master

2. **보스 선택**:
   - **A (All)**: 전체 15개 보스
   - **M (Main)**: 메인 보스 5개 (Cursed Knight, Fire Dragon, Ice Titan, Shadow Demon, Ancient Golem)
   - **C (Custom)**: 직접 선택 (예: 1,3,5)

3. **AI 난이도**:
   - Easy (60%), Medium (75%), Hard (85%), Expert (95%)

4. **전투 횟수**:
   - Quick (20회) - 빠름, 정확도 낮음
   - Standard (50회) - 균형
   - Accurate (100회) - 느림, 정확도 높음
   - Very Accurate (200회) - 매우 느림, 매우 정확

## 출력 결과

### 1. 콘솔 출력

#### Summary
- 전체 분석 통계 (테스트한 장비 수, 보스 수, 총 전투 수, 소요 시간)

#### Best Equipment for Each Boss
```
Boss                      Best Equipment                             Win Rate    Score
----------------------------------------------------------------------------------------------------
Cursed Knight             Heavy War Bow + Iron Guardian Set             80.0%   56.132
Fire Dragon               Hunter's Bow + Iron Guardian Set              43.3%   30.410
Shadow Demon              Heavy War Bow + Iron Guardian Set             66.7%   46.775
```

#### Most Versatile Equipment (Top 5)
- 여러 보스에 대해 평균적으로 가장 좋은 성능을 보이는 장비 조합

#### Win Rate Matrix
- 장비 × 보스 매트릭스 형태의 승률 표

### 2. CSV 파일

`analysis_results/[character_id]_vs_bosses_[timestamp].csv`

- 엑셀에서 열 수 있는 상세 데이터
- 각 장비-보스 조합별 승률, 평균 HP, 평균 킬 타임, 점수 포함

### 3. 히트맵 이미지

`analysis_results/[character_id]_heatmap_[timestamp].png`

- 승률을 색상으로 표현한 히트맵
- 빨강(낮은 승률) → 노랑 → 초록(높은 승률)
- 각 셀에 승률 퍼센트 표시

## 사용 예시

### 예시 1: Hunter 클래스 빠른 테스트

```
Select character: 1 (Hunter)
Select option: M (Main bosses)
Select difficulty: 3 (Hard - 85%)
Select option: 1 (Quick test - 20 battles)
```

**결과**:
- 12개 장비 조합 × 5개 보스 × 20회 = 1200 전투
- 예상 소요 시간: ~6초

### 예시 2: Warrior 클래스 정확한 분석

```
Select character: 2 (Warrior)
Select option: A (All bosses)
Select difficulty: 3 (Hard - 85%)
Select option: 3 (Accurate - 100 battles)
```

**결과**:
- 12개 장비 조합 × 15개 보스 × 100회 = 18000 전투
- 예상 소요 시간: ~90초 (1.5분)

## 점수 계산 방식

각 장비-보스 조합의 점수는 다음과 같이 계산됩니다:

```
Score = (Win Rate × 0.7) + (Avg HP Left × 0.2) + (Speed Bonus × 0.1)
```

- **승률 (70%)**: 가장 중요한 요소
- **남은 HP (20%)**: 여유있게 승리하는지
- **킬 타임 (10%)**: 빠르게 처치하는지

## 팁

### 빠른 분석
- Main bosses (5개) 선택
- Quick test (20회) 선택
- 약 5-10초 소요

### 정확한 분석
- All bosses (15개) 선택
- Accurate (100회) 이상 선택
- 약 1-3분 소요

### 특정 보스에 집중
- Custom 선택으로 관심있는 보스만 선택
- 예: "1,2,5" → Cursed Knight, Fire Dragon, Ancient Golem

## 결과 해석

### Best Equipment for Each Boss
- 특정 보스를 공략할 때 어떤 장비를 사용할지 결정

### Most Versatile Equipment
- 여러 보스를 상대할 때 범용적으로 사용할 장비 선택
- 장비 변경 없이 다양한 보스와 싸울 때 유용

### Win Rate Matrix
- 장비별 강점/약점 파악
- 특정 장비가 어떤 타입의 보스에 강한지 확인

## 문제 해결

### "ModuleNotFoundError: No module named 'src'"
- FSMTest 루트 디렉토리에서 실행하세요
- `cd FSMTest` 후 `python tools/equipment_vs_bosses_analyzer.py`

### 너무 오래 걸림
- 보스 수를 줄이세요 (Custom 선택)
- 전투 횟수를 줄이세요 (Quick test)

### 결과 파일을 찾을 수 없음
- `analysis_results/` 폴더를 확인하세요
- 파일명에 타임스탬프가 포함되어 있습니다

## 고급 사용

### Python 코드로 직접 사용

```python
from tools.equipment_vs_bosses_analyzer import MultiBossEquipmentAnalyzer
from tools.equipment_vs_bosses_analyzer import ConsoleReporter, CSVReporter, HeatmapVisualizer

# 분석 실행
analyzer = MultiBossEquipmentAnalyzer()
result = analyzer.analyze_character_vs_bosses(
    character_id="default_hunter",
    boss_ids=["cursed_knight", "fire_dragon", "shadow_demon"],
    ai_skill=0.85,
    num_battles_per_test=50,
    show_progress=True
)

# 결과 출력
ConsoleReporter.print_summary(result)
ConsoleReporter.print_best_per_boss(result)
ConsoleReporter.print_versatile_equipment(result, top_n=5)

# 결과 저장
CSVReporter.save_detailed_results(result)
HeatmapVisualizer.create_win_rate_heatmap(result)
```

## 제작 정보

- **도구 파일**: `tools/equipment_vs_bosses_analyzer.py`
- **의존성**: src.combat, src.data, numpy, matplotlib
- **결과 저장 위치**: `analysis_results/`
