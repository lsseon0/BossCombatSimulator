"""
간편 실행 스크립트 - 장비 vs 보스 분석
입력 없이 바로 실행됩니다.
"""

import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
os.chdir(str(project_root))

from tools.equipment_vs_bosses_analyzer import MultiBossEquipmentAnalyzer
from tools.equipment_vs_bosses_analyzer import ConsoleReporter, CSVReporter, HeatmapVisualizer

# ========================================
# 여기서 설정을 변경하세요!
# ========================================

# 캐릭터 선택 (하나만 선택)
CHARACTER_ID = "default_hunter"  # 변경 가능
# 가능한 값: default_hunter, aggressive_warrior, defensive_knight, nimble_rogue,
#           heavy_berserker, stamina_master, tank, glass_cannon, speedster, parry_master

# 보스 선택 (리스트로 여러 개 선택 가능)
BOSS_IDS = ["cursed_knight", "fire_dragon", "ice_titan", "shadow_demon", "ancient_golem"]
# 모든 보스: ["cursed_knight", "fire_dragon", "ice_titan", "shadow_demon", "ancient_golem",
#            "berserker_chief", "tutorial_dummy", "glass_boss", "speed_demon", "poison_drake",
#            "frost_giant", "nightmare_king", "mini_goblin", "elite_guard", "corrupted_mage"]

# AI 난이도 (0.6=쉬움, 0.75=보통, 0.85=어려움, 0.95=전문가)
AI_SKILL = 0.85

# 전투 횟수 (20=빠름, 50=표준, 100=정확, 200=매우정확)
NUM_BATTLES = 50

# ========================================

def main():
    print("\n" + "=" * 100)
    print(" " * 30 + "장비 vs 보스 분석기")
    print("=" * 100)
    print(f"\n설정:")
    print(f"  캐릭터: {CHARACTER_ID}")
    print(f"  보스 수: {len(BOSS_IDS)}개")
    print(f"  AI 난이도: {AI_SKILL:.0%}")
    print(f"  전투 횟수: {NUM_BATTLES}회")
    print()

    # 분석 실행
    analyzer = MultiBossEquipmentAnalyzer(verbose=True)

    result = analyzer.analyze_character_vs_bosses(
        character_id=CHARACTER_ID,
        boss_ids=BOSS_IDS,
        ai_skill=AI_SKILL,
        num_battles_per_test=NUM_BATTLES,
        show_progress=True
    )

    # 콘솔 출력
    ConsoleReporter.print_summary(result)
    ConsoleReporter.print_best_per_boss(result)
    ConsoleReporter.print_versatile_equipment(result, top_n=5)

    # 장비 수가 적으면 매트릭스 출력
    if len(result.equipment_setups) <= 20:
        ConsoleReporter.print_win_rate_matrix(result)

    # 결과 저장
    print("\n" + "=" * 100)
    print("결과 저장 중...")
    print("=" * 100)

    csv_path = CSVReporter.save_detailed_results(result)
    heatmap_path = HeatmapVisualizer.create_win_rate_heatmap(result)

    print("\n" + "=" * 100)
    print("분석 완료!")
    print("=" * 100)
    print(f"\n결과 파일:")
    print(f"  CSV:     {csv_path}")
    print(f"  히트맵:  {heatmap_path}")
    print("\n히트맵 파일을 열어서 시각적으로 확인하세요!")
    print("CSV 파일은 엑셀에서 열 수 있습니다.")
    print("=" * 100)

    input("\n\nEnter 키를 눌러 종료...")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("\n" + "=" * 100)
        print("에러 발생!")
        print("=" * 100)
        print(f"\n에러: {e}")
        print("\n스택 트레이스:")
        import traceback
        traceback.print_exc()
        print("=" * 100)
        input("\n\nEnter 키를 눌러 종료...")
