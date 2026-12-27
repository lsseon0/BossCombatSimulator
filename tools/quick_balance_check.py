"""
Quick Balance Check - Fast analysis with minimal battles
Perfect for quick sanity checks during development
"""

# --- path bootstrap: lets this tool run as `python tools/<name>.py` or `python -m tools.<name>` ---
import os as _os, sys as _sys
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.join(_ROOT, "tools"), _ROOT):
    if _p not in _sys.path:
        _sys.path.insert(0, _p)
_os.chdir(_ROOT)
# -----------------------------------------------------------------------------------------------

from src.combat.combat_simulator import CombatSimulator
from src.data.stat_loader import get_stat_db
import numpy as np


def quick_check(num_battles=5, ai_skill=0.85):
    """
    Super fast balance check with minimal battles
    Good for quick iteration during development

    Args:
        num_battles: Number of battles per matchup (default: 5 for speed)
        ai_skill: AI skill level
    """
    stat_db = get_stat_db()
    simulator = CombatSimulator(verbose=False)

    characters = stat_db.list_characters()
    bosses = ['cursed_knight', 'fire_dragon', 'ice_titan', 'shadow_demon', 'ancient_golem']

    print("=" * 80)
    print("QUICK BALANCE CHECK (Fast Mode)")
    print("=" * 80)
    print(f"Battles per matchup: {num_battles} (increase for accuracy)")
    print(f"Total battles: {len(characters) * len(bosses) * num_battles}")
    print()

    # Collect results
    results = {}

    for boss_id in bosses:
        boss = stat_db.get_monster(boss_id)
        boss_name = boss.monster_name if boss else boss_id

        print(f"Testing vs {boss_name}...", end=" ", flush=True)

        boss_results = []

        for char_id in characters:
            logs = simulator.run_batch(
                character_id=char_id,
                monster_id=boss_id,
                ai_skill=ai_skill,
                num_battles=num_battles,
                show_progress=False
            )

            stats = simulator.get_statistics(logs)
            boss_results.append((char_id, stats['win_rate']))

        results[boss_id] = boss_results
        avg_win = np.mean([wr for _, wr in boss_results])

        # Status indicator
        if avg_win > 75:
            status = "TOO EASY"
        elif avg_win < 45:
            status = "TOO HARD"
        else:
            status = "OK"

        print(f"{avg_win:.1f}% [{status}]")

    # Print summary
    print()
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)

    # Boss summary
    print("\nBoss Balance:")
    print("-" * 80)
    for boss_id, boss_results in results.items():
        boss = stat_db.get_monster(boss_id)
        boss_name = boss.monster_name if boss else boss_id

        win_rates = [wr for _, wr in boss_results]
        avg_win = np.mean(win_rates)
        std_win = np.std(win_rates)

        if avg_win > 75:
            recommendation = "→ Buff boss (too easy)"
        elif avg_win < 45:
            recommendation = "→ Nerf boss (too hard)"
        else:
            recommendation = "→ Good balance"

        print(f"{boss_name:<25} Avg: {avg_win:5.1f}% | Std: {std_win:5.1f}% | {recommendation}")

    # Character summary
    print("\nCharacter Balance:")
    print("-" * 80)

    char_avg_wins = {}
    for char_id in characters:
        char = stat_db.get_character(char_id)
        char_name = char.character_name if char else char_id

        wins = []
        for boss_id, boss_results in results.items():
            for cid, wr in boss_results:
                if cid == char_id:
                    wins.append(wr)
                    break

        avg_win = np.mean(wins)
        char_avg_wins[char_name] = avg_win

    # Sort and print
    sorted_chars = sorted(char_avg_wins.items(), key=lambda x: x[1], reverse=True)

    for char_name, avg_win in sorted_chars:
        if avg_win > 85:
            recommendation = "→ Too strong"
        elif avg_win < 35:
            recommendation = "→ Too weak"
        else:
            recommendation = "→ Good"

        print(f"{char_name:<25} {avg_win:5.1f}% | {recommendation}")

    print("=" * 80)
    print("\nFor detailed analysis, use:")
    print("  - Interactive Dashboard: python interactive_dashboard.py")
    print("  - Full Analysis: python analyze_balance.py")
    print("=" * 80)


if __name__ == "__main__":
    import sys

    # Parse arguments
    num_battles = 5
    if len(sys.argv) > 1:
        try:
            num_battles = int(sys.argv[1])
        except ValueError:
            print(f"Usage: python {sys.argv[0]} [num_battles]")
            print(f"Example: python {sys.argv[0]} 10")
            sys.exit(1)

    quick_check(num_battles=num_battles)
