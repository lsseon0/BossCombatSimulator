"""
Balance Analysis - Test all characters against all bosses
Find win rates to identify balance issues
"""

# --- path bootstrap: lets this tool run as `python tools/<name>.py` or `python -m tools.<name>` ---
import os as _os, sys as _sys
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.join(_ROOT, "tools"), _ROOT):
    if _p not in _sys.path:
        _sys.path.insert(0, _p)
_os.chdir(_ROOT)
# -----------------------------------------------------------------------------------------------

from equipment_optimizer import CharacterComparator, EquipmentOptimizer
from src.data.stat_loader import get_stat_db
import time


def analyze_all_matchups(num_battles_per_setup=20, ai_skill=0.85):
    """
    Test all characters against all bosses

    Args:
        num_battles_per_setup: Number of battles per equipment setup
        ai_skill: AI skill level (same for all)

    Returns:
        Dictionary with results
    """
    stat_db = get_stat_db()
    comparator = CharacterComparator()

    all_characters = stat_db.list_characters()
    # Focus on main bosses
    main_bosses = ["cursed_knight", "fire_dragon", "ice_titan", "shadow_demon", "ancient_golem"]

    print("=" * 100)
    print("COMPLETE BALANCE ANALYSIS")
    print("=" * 100)
    print(f"Testing {len(all_characters)} characters against {len(main_bosses)} bosses")
    print(f"AI Skill: {ai_skill:.0%}")
    print(f"Battles per setup: {num_battles_per_setup}")
    print()

    # Store results: boss_id -> [(character, best_result), ...]
    results_by_boss = {}

    total_start = time.time()

    for boss_id in main_bosses:
        print(f"\n{'='*100}")
        print(f"TESTING VS {boss_id.upper()}")
        print(f"{'='*100}")

        character_results = comparator.compare_all_characters(
            monster_id=boss_id,
            ai_skill=ai_skill,
            num_battles_per_setup=num_battles_per_setup,
            show_progress=False
        )

        # Sort by score
        best_results = [result[0] for result in character_results]
        best_results.sort(key=lambda r: r.score(), reverse=True)

        results_by_boss[boss_id] = best_results

        # Show top 3 and bottom 3
        print(f"\nTop 3 vs {boss_id}:")
        for i, result in enumerate(best_results[:3], 1):
            print(f"  {i}. {result.character_name:<20} - Win: {result.win_rate:5.1f}% | Score: {result.score():.3f}")

        print(f"\nBottom 3 vs {boss_id}:")
        for i, result in enumerate(best_results[-3:], 1):
            rank = len(best_results) - 3 + i
            print(f"  {rank}. {result.character_name:<20} - Win: {result.win_rate:5.1f}% | Score: {result.score():.3f}")

    total_time = time.time() - total_start
    print(f"\n{'='*100}")
    print(f"Analysis complete in {total_time:.1f}s")
    print(f"{'='*100}")

    return results_by_boss


def print_balance_report(results_by_boss):
    """Print comprehensive balance report"""

    print("\n\n" + "=" * 100)
    print("BALANCE REPORT SUMMARY")
    print("=" * 100)

    stat_db = get_stat_db()
    all_characters = stat_db.list_characters()

    # Calculate average win rate per character across all bosses
    character_avg_wins = {}
    character_scores = {}

    for char_id in all_characters:
        char_stats = stat_db.get_character(char_id)
        char_name = char_stats.character_name

        win_rates = []
        scores = []

        for boss_id, results in results_by_boss.items():
            for result in results:
                if result.character_id == char_id:
                    win_rates.append(result.win_rate)
                    scores.append(result.score())
                    break

        if win_rates:
            character_avg_wins[char_name] = sum(win_rates) / len(win_rates)
            character_scores[char_name] = sum(scores) / len(scores)

    # Sort by average win rate
    sorted_chars = sorted(character_avg_wins.items(), key=lambda x: x[1], reverse=True)

    print("\nOVERALL CHARACTER STRENGTH (Average across all bosses):")
    print("-" * 100)
    print(f"{'Rank':<6}{'Character':<20}{'Avg Win Rate':>15}{'Avg Score':>15}{'Rating':>15}")
    print("-" * 100)

    for i, (char_name, avg_win) in enumerate(sorted_chars, 1):
        avg_score = character_scores[char_name]

        if avg_win >= 90:
            rating = "Too Strong"
        elif avg_win >= 70:
            rating = "Strong"
        elif avg_win >= 50:
            rating = "Balanced"
        elif avg_win >= 30:
            rating = "Weak"
        else:
            rating = "Too Weak"

        print(f"{i:<6}{char_name:<20}{avg_win:>14.1f}%{avg_score:>15.3f}{rating:>15}")

    print("=" * 100)

    # Boss difficulty analysis
    print("\n\nBOSS DIFFICULTY ANALYSIS:")
    print("-" * 100)
    print(f"{'Boss':<25}{'Avg Win Rate vs Boss':>25}{'Difficulty':>20}")
    print("-" * 100)

    boss_difficulties = {}
    for boss_id, results in results_by_boss.items():
        avg_win_rate = sum(r.win_rate for r in results) / len(results)
        boss_difficulties[boss_id] = avg_win_rate

        if avg_win_rate >= 80:
            difficulty = "Too Easy"
        elif avg_win_rate >= 60:
            difficulty = "Easy"
        elif avg_win_rate >= 40:
            difficulty = "Balanced"
        elif avg_win_rate >= 20:
            difficulty = "Hard"
        else:
            difficulty = "Too Hard"

        monster = stat_db.get_monster(boss_id)
        boss_name = monster.monster_name if monster else boss_id

        print(f"{boss_name:<25}{avg_win_rate:>24.1f}%{difficulty:>20}")

    print("=" * 100)

    # Character vs Boss matrix
    print("\n\nWIN RATE MATRIX (Character vs Boss):")
    print("-" * 100)

    # Header
    boss_names = []
    for boss_id in results_by_boss.keys():
        monster = stat_db.get_monster(boss_id)
        boss_names.append(monster.monster_name[:12] if monster else boss_id[:12])

    print(f"{'Character':<20}", end="")
    for boss_name in boss_names:
        print(f"{boss_name:>12}", end=" ")
    print()
    print("-" * 100)

    # Data rows
    for char_id in all_characters:
        char_stats = stat_db.get_character(char_id)
        char_name = char_stats.character_name

        print(f"{char_name:<20}", end="")

        for boss_id in results_by_boss.keys():
            results = results_by_boss[boss_id]
            win_rate = 0
            for result in results:
                if result.character_id == char_id:
                    win_rate = result.win_rate
                    break

            # Color code: 80+ good, 40-80 ok, <40 bad
            if win_rate >= 80:
                print(f"{win_rate:>11.0f}%", end=" ")
            elif win_rate >= 40:
                print(f"{win_rate:>11.0f}%", end=" ")
            else:
                print(f"{win_rate:>11.0f}%", end=" ")

        print()

    print("=" * 100)


if __name__ == "__main__":
    # Run full analysis (quick version)
    results = analyze_all_matchups(num_battles_per_setup=15, ai_skill=0.85)

    # Print comprehensive report
    print_balance_report(results)

    print("\n\nBalance analysis complete!")
    print("Use this data to adjust monster stats for better character variety.")
