"""
Apply Balance Recommendations - Automatically update CSV files
Reads recommendations and applies them to monster_stats.csv
"""

# --- path bootstrap: lets this tool run as `python tools/<name>.py` or `python -m tools.<name>` ---
import os as _os, sys as _sys
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.join(_ROOT, "tools"), _ROOT):
    if _p not in _sys.path:
        _sys.path.insert(0, _p)
_os.chdir(_ROOT)
# -----------------------------------------------------------------------------------------------

import csv
import os
import shutil
from datetime import datetime
from typing import Dict
from monte_carlo_balancer import BalanceResult
from src.data.stat_loader import get_stat_db


def backup_csv(filepath: str) -> str:
    """Create backup of CSV file"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = f"{filepath}.backup_{timestamp}"
    shutil.copy(filepath, backup_path)
    return backup_path


def apply_recommendations_to_csv(
    results: Dict[str, BalanceResult],
    csv_path: str = "data/monster_stats.csv",
    create_backup: bool = True,
    dry_run: bool = False
) -> None:
    """
    Apply balance recommendations to monster CSV file

    Args:
        results: Dictionary of monster_id -> BalanceResult
        csv_path: Path to monster stats CSV
        create_backup: Create backup before modifying
        dry_run: Show changes without applying them
    """
    if not os.path.exists(csv_path):
        print(f"Error: CSV file not found at {csv_path}")
        return

    # Backup
    if create_backup and not dry_run:
        backup_path = backup_csv(csv_path)
        print(f"Backup created: {backup_path}")

    # Read current CSV
    rows = []
    headers = []

    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames
        rows = list(reader)

    # Apply modifications
    changes = []

    for row in rows:
        monster_id = row['monster_id']

        if monster_id in results:
            result = results[monster_id]
            mod = result.modification

            # Store changes for display
            change_log = {
                'monster_id': monster_id,
                'monster_name': row['monster_name'],
                'changes': []
            }

            # Apply changes
            if mod.max_health != 0:
                old_val = float(row['max_health'])
                new_val = old_val + mod.max_health
                change_log['changes'].append(f"HP: {old_val:.0f} → {new_val:.0f}")
                row['max_health'] = str(int(new_val))

            if mod.attack_damage != 0:
                old_val = float(row['attack_damage'])
                new_val = old_val + mod.attack_damage
                change_log['changes'].append(f"ATK: {old_val:.0f} → {new_val:.0f}")
                row['attack_damage'] = str(int(new_val))

            if mod.defense != 0:
                old_val = float(row['defense'])
                new_val = old_val + mod.defense
                change_log['changes'].append(f"DEF: {old_val:.0f} → {new_val:.0f}")
                row['defense'] = str(int(new_val))

            if mod.move_speed != 0:
                old_val = float(row['move_speed'])
                new_val = old_val + mod.move_speed
                change_log['changes'].append(f"SPD: {old_val:.0f} → {new_val:.0f}")
                row['move_speed'] = str(int(new_val))

            if mod.phase2_speed_mult != 0:
                old_val = float(row['phase2_speed_mult'])
                new_val = old_val + mod.phase2_speed_mult
                change_log['changes'].append(f"P2 SPD: {old_val:.2f} → {new_val:.2f}")
                row['phase2_speed_mult'] = f"{new_val:.2f}"

            if mod.phase2_damage_mult != 0:
                old_val = float(row['phase2_damage_mult'])
                new_val = old_val + mod.phase2_damage_mult
                change_log['changes'].append(f"P2 DMG: {old_val:.2f} → {new_val:.2f}")
                row['phase2_damage_mult'] = f"{new_val:.2f}"

            if mod.phase3_speed_mult != 0:
                old_val = float(row['phase3_speed_mult'])
                new_val = old_val + mod.phase3_speed_mult
                change_log['changes'].append(f"P3 SPD: {old_val:.2f} → {new_val:.2f}")
                row['phase3_speed_mult'] = f"{new_val:.2f}"

            if mod.phase3_damage_mult != 0:
                old_val = float(row['phase3_damage_mult'])
                new_val = old_val + mod.phase3_damage_mult
                change_log['changes'].append(f"P3 DMG: {old_val:.2f} → {new_val:.2f}")
                row['phase3_damage_mult'] = f"{new_val:.2f}"

            if change_log['changes']:
                changes.append(change_log)

    # Print changes
    print("\n" + "=" * 80)
    if dry_run:
        print("DRY RUN - Changes that WOULD be applied:")
    else:
        print("Applying the following changes:")
    print("=" * 80)

    if not changes:
        print("No changes to apply")
        return

    for change in changes:
        print(f"\n{change['monster_name']} ({change['monster_id']}):")
        for change_text in change['changes']:
            print(f"  • {change_text}")

    print("\n" + "=" * 80)

    if dry_run:
        print("\nDry run complete. No files were modified.")
        print("Run with dry_run=False to apply changes.")
        return

    # Confirm
    response = input("\nApply these changes? (yes/no): ").strip().lower()
    if response != 'yes':
        print("Changes cancelled")
        return

    # Write updated CSV
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)

    print(f"\n✓ Changes applied to {csv_path}")
    print(f"✓ Backup saved")
    print("\nYou can now test the new balance!")


def apply_from_batch_optimizer(
    csv_recommendations_path: str = "logs/balance_recommendations.csv",
    dry_run: bool = False
):
    """
    Apply recommendations from batch optimizer CSV

    Args:
        csv_recommendations_path: Path to recommendations CSV
        dry_run: Preview changes without applying
    """
    if not os.path.exists(csv_recommendations_path):
        print(f"Error: Recommendations file not found: {csv_recommendations_path}")
        print("\nRun batch_optimizer.py first to generate recommendations")
        return

    stat_db = get_stat_db()

    # Read recommendations
    print("=" * 80)
    print("APPLYING BATCH OPTIMIZER RECOMMENDATIONS")
    print("=" * 80)
    print(f"Reading from: {csv_recommendations_path}")
    print()

    results = {}

    with open(csv_recommendations_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        for row in reader:
            from monte_carlo_balancer import StatModification, BalanceResult

            monster_id = row['monster_id']

            # Build modification
            mod = StatModification(
                max_health=float(row['hp_change']),
                attack_damage=float(row['attack_change']),
                defense=float(row['defense_change']),
                move_speed=float(row['speed_change']),
                phase2_speed_mult=0,  # Not in CSV
                phase2_damage_mult=0,
                phase3_speed_mult=0,
                phase3_damage_mult=0
            )

            # Create dummy result
            result = BalanceResult(
                monster_id=monster_id,
                modification=mod,
                avg_win_rate=float(row['avg_win_rate']),
                std_win_rate=0,
                min_win_rate=0,
                max_win_rate=0,
                character_win_rates={},
                score=float(row['score']),
                num_tests=0
            )

            results[monster_id] = result

    # Apply
    apply_recommendations_to_csv(results, dry_run=dry_run)


if __name__ == "__main__":
    import sys

    print("\n" + "=" * 80)
    print("BALANCE RECOMMENDATION APPLIER")
    print("=" * 80)
    print()
    print("This tool applies optimization results to monster_stats.csv")
    print()
    print("Options:")
    print("  1. Apply from batch_optimizer results (logs/balance_recommendations.csv)")
    print("  2. Dry run (preview changes without applying)")
    print()

    if len(sys.argv) > 1 and sys.argv[1] == "--dry-run":
        print("DRY RUN MODE ENABLED")
        apply_from_batch_optimizer(dry_run=True)
    else:
        apply_from_batch_optimizer(dry_run=False)
