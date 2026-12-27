"""
Character Optimizer Menu - Interactive menu for finding optimal setups
Provides easy access to equipment optimization and character comparison
"""

# --- path bootstrap: lets this tool run as `python tools/<name>.py` or `python -m tools.<name>` ---
import os as _os, sys as _sys
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.join(_ROOT, "tools"), _ROOT):
    if _p not in _sys.path:
        _sys.path.insert(0, _p)
_os.chdir(_ROOT)
# -----------------------------------------------------------------------------------------------

from equipment_optimizer import EquipmentOptimizer, CharacterComparator
from src.data.stat_loader import get_stat_db


def get_input_choice(prompt: str, num_options: int, default: int = 1) -> int:
    """Generic input handler with validation"""
    choice = input(prompt).strip()
    try:
        idx = int(choice) - 1 if choice else default - 1
        return max(0, min(idx, num_options - 1))
    except ValueError:
        return default - 1


def get_int_input(prompt: str, default: int, min_val: int = 1, max_val: int = 1000) -> int:
    """Get integer input with validation"""
    value = input(prompt).strip()
    try:
        result = int(value) if value else default
        return max(min_val, min(result, max_val))
    except ValueError:
        return default


def get_float_input(prompt: str, default: float, min_val: float = 0.0, max_val: float = 1.0) -> float:
    """Get float input with validation"""
    value = input(prompt).strip()
    try:
        result = float(value) if value else default
        return max(min_val, min(result, max_val))
    except ValueError:
        return default


def optimize_single_character_menu():
    """Menu for optimizing a single character"""
    stat_db = get_stat_db()

    print("\n" + "=" * 80)
    print("OPTIMIZE SINGLE CHARACTER")
    print("=" * 80)

    # Select character
    characters = stat_db.list_characters()
    print("\nAvailable Characters:")
    for i, char_id in enumerate(characters, 1):
        char = stat_db.get_character(char_id)
        print(f"  {i}. {char.character_name} ({char_id})")

    char_idx = get_input_choice(f"\nSelect character (1-{len(characters)}, default 1): ", len(characters))
    character_id = characters[char_idx]

    # Select boss
    monsters = stat_db.list_monsters()
    print("\nAvailable Bosses:")
    for i, monster_id in enumerate(monsters, 1):
        monster = stat_db.get_monster(monster_id)
        print(f"  {i}. {monster.monster_name} ({monster_id})")

    monster_idx = get_input_choice(f"\nSelect boss (1-{len(monsters)}, default 2): ", len(monsters), default=2)
    monster_id = monsters[monster_idx]

    # AI skill level
    ai_skill = get_float_input("\nAI Skill Level (0.0-1.0, default 0.85): ", 0.85, 0.0, 1.0)

    # Battles per setup
    num_battles = get_int_input("\nBattles per setup (1-100, default 20): ", 20, 1, 100)

    # Show top N results
    show_top_n = get_int_input("\nShow top N setups (1-20, default 5): ", 5, 1, 20)

    # Confirm
    char = stat_db.get_character(character_id)
    monster = stat_db.get_monster(monster_id)

    print("\n" + "-" * 80)
    print("CONFIGURATION:")
    print(f"  Character: {char.character_name}")
    print(f"  Boss: {monster.monster_name}")
    print(f"  AI Skill: {ai_skill:.0%}")
    print(f"  Battles per setup: {num_battles}")
    print("-" * 80)

    confirm = input("\nProceed? (Y/n): ").strip().lower()
    if confirm and confirm != 'y':
        print("Cancelled.")
        return

    # Run optimization
    optimizer = EquipmentOptimizer()
    best_result, all_results = optimizer.find_best_equipment(
        character_id=character_id,
        monster_id=monster_id,
        ai_skill=ai_skill,
        num_battles_per_setup=num_battles,
        show_progress=True
    )

    if best_result:
        optimizer.print_optimization_results(best_result, all_results, show_top_n=show_top_n)

        # Ask to save
        save = input("\nSave results to CSV? (y/N): ").strip().lower()
        if save == 'y':
            optimizer.simulator.save_logs_to_csv()


def compare_all_characters_menu():
    """Menu for comparing all characters"""
    stat_db = get_stat_db()

    print("\n" + "=" * 80)
    print("COMPARE ALL CHARACTERS")
    print("=" * 80)

    # Select boss
    monsters = stat_db.list_monsters()
    print("\nAvailable Bosses:")
    for i, monster_id in enumerate(monsters, 1):
        monster = stat_db.get_monster(monster_id)
        print(f"  {i}. {monster.monster_name} ({monster_id})")

    monster_idx = get_input_choice(f"\nSelect boss (1-{len(monsters)}, default 2): ", len(monsters), default=2)
    monster_id = monsters[monster_idx]

    # AI skill level
    ai_skill = get_float_input("\nAI Skill Level (0.0-1.0, default 0.85): ", 0.85, 0.0, 1.0)

    # Battles per setup
    num_battles = get_int_input("\nBattles per setup (1-100, default 20): ", 20, 1, 100)

    # Confirm
    monster = stat_db.get_monster(monster_id)

    print("\n" + "-" * 80)
    print("CONFIGURATION:")
    print(f"  Boss: {monster.monster_name}")
    print(f"  AI Skill: {ai_skill:.0%} (same for all characters)")
    print(f"  Battles per setup: {num_battles}")
    print(f"  Total characters: {len(stat_db.list_characters())}")
    print("-" * 80)

    # Estimate time
    # Rough estimate: 0.05s per battle
    total_characters = len(stat_db.list_characters())
    # Estimate ~10 equipment combos per character on average
    avg_combos = 10
    total_battles_estimate = total_characters * avg_combos * num_battles
    estimated_time = total_battles_estimate * 0.05

    print(f"\nEstimated time: {estimated_time:.1f}s (~{estimated_time/60:.1f} minutes)")

    confirm = input("\nProceed? (Y/n): ").strip().lower()
    if confirm and confirm != 'y':
        print("Cancelled.")
        return

    # Run comparison
    comparator = CharacterComparator()
    character_results = comparator.compare_all_characters(
        monster_id=monster_id,
        ai_skill=ai_skill,
        num_battles_per_setup=num_battles,
        show_progress=True
    )

    comparator.print_character_comparison(character_results)

    # Ask to save
    save = input("\nSave results to CSV? (y/N): ").strip().lower()
    if save == 'y':
        comparator.optimizer.simulator.save_logs_to_csv()


def quick_comparison_menu():
    """Quick comparison with default settings"""
    stat_db = get_stat_db()

    print("\n" + "=" * 80)
    print("QUICK COMPARISON")
    print("=" * 80)
    print("\nThis will test all characters against a boss with default settings:")
    print("  Boss: Cursed Knight")
    print("  AI Skill: 85%")
    print("  Battles per setup: 10 (quick test)")
    print()

    confirm = input("Proceed? (Y/n): ").strip().lower()
    if confirm and confirm != 'y':
        print("Cancelled.")
        return

    # Run quick comparison
    comparator = CharacterComparator()
    character_results = comparator.compare_all_characters(
        monster_id="cursed_knight",
        ai_skill=0.85,
        num_battles_per_setup=10,
        show_progress=True
    )

    comparator.print_character_comparison(character_results)


def main():
    """Main menu"""
    print("\n" + "=" * 80)
    print("CHARACTER & EQUIPMENT OPTIMIZER")
    print("=" * 80)
    print("\nFind the best equipment setup for each character!")
    print("Compare all characters at the same skill level.")

    while True:
        print("\n" + "=" * 80)
        print("MENU")
        print("=" * 80)
        print("1. Optimize Single Character")
        print("   → Find best weapon + armor for one character vs a boss")
        print()
        print("2. Compare All Characters")
        print("   → Test all characters with optimal equipment against same boss")
        print()
        print("3. Quick Comparison (default settings)")
        print("   → Fast test: All characters vs Cursed Knight (85% AI, 10 battles)")
        print()
        print("4. Exit")
        print()

        choice = get_input_choice("Select option (1-4): ", 4, default=1)

        if choice == 0:
            optimize_single_character_menu()
        elif choice == 1:
            compare_all_characters_menu()
        elif choice == 2:
            quick_comparison_menu()
        elif choice == 3:
            print("\nGoodbye!")
            break


if __name__ == "__main__":
    main()
