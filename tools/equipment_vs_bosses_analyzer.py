"""
Equipment vs Bosses Analyzer - Compare equipment performance across multiple bosses
Tests all equipment combinations for a character class against multiple bosses
"""

# --- path bootstrap: lets this tool run as `python tools/<name>.py` or `python -m tools.<name>` ---
import os as _os, sys as _sys
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.join(_ROOT, "tools"), _ROOT):
    if _p not in _sys.path:
        _sys.path.insert(0, _p)
_os.chdir(_ROOT)
# -----------------------------------------------------------------------------------------------

import sys
import os
from pathlib import Path

# Add project root to path and change working directory
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Change working directory to project root (important for data file paths)
os.chdir(str(project_root))

import time
import csv
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, field
from src.combat.combat_simulator import CombatSimulator
from src.data.equipment_loader import get_equipment_db
from src.data.stat_loader import get_stat_db
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors


@dataclass
class EquipmentSetup:
    """Single equipment configuration"""
    weapon_id: Optional[str]
    weapon_name: str
    armor_group_id: Optional[str]
    armor_group_name: str

    def __str__(self):
        return f"{self.weapon_name} + {self.armor_group_name}"

    def short_name(self):
        """Shorter name for display in tables"""
        weapon = self.weapon_name.replace("'s ", " ").replace(" Bow", "").replace(" Sword", "").replace(" Blade", "")
        armor = self.armor_group_name.replace(" Set", "").replace(" Guardian", "").replace(" Honor", "")
        return f"{weapon}/{armor}"


@dataclass
class BossTestResult:
    """Result from testing one equipment setup against one boss"""
    equipment: EquipmentSetup
    boss_id: str
    boss_name: str
    win_rate: float
    avg_combat_time: float
    avg_player_hp: float
    avg_attacks: float
    total_battles: int

    def score(self) -> float:
        """Calculate overall score (higher is better)"""
        win_score = self.win_rate * 0.7
        hp_score = (self.avg_player_hp / 100.0) * 0.2
        if self.avg_combat_time > 0:
            time_score = max(0, (60 - self.avg_combat_time) / 60) * 0.1
        else:
            time_score = 0
        return win_score + hp_score + time_score


@dataclass
class AnalysisResult:
    """Complete analysis result for one character across multiple bosses"""
    character_id: str
    character_name: str
    boss_ids: List[str]
    boss_names: List[str]
    equipment_setups: List[EquipmentSetup]
    results_matrix: Dict[str, Dict[str, BossTestResult]]  # equipment_str -> boss_id -> result
    total_battles: int
    analysis_time: float

    def get_result(self, equipment: EquipmentSetup, boss_id: str) -> Optional[BossTestResult]:
        """Get result for specific equipment and boss"""
        eq_key = str(equipment)
        if eq_key in self.results_matrix and boss_id in self.results_matrix[eq_key]:
            return self.results_matrix[eq_key][boss_id]
        return None

    def get_best_equipment_for_boss(self, boss_id: str) -> Tuple[EquipmentSetup, BossTestResult]:
        """Find best equipment for a specific boss"""
        best_equipment = None
        best_result = None
        best_score = -1

        for equipment in self.equipment_setups:
            result = self.get_result(equipment, boss_id)
            if result and result.score() > best_score:
                best_score = result.score()
                best_equipment = equipment
                best_result = result

        return best_equipment, best_result

    def get_most_versatile_equipment(self) -> Tuple[EquipmentSetup, float]:
        """Find equipment with best average performance across all bosses"""
        best_equipment = None
        best_avg_score = -1

        for equipment in self.equipment_setups:
            scores = []
            for boss_id in self.boss_ids:
                result = self.get_result(equipment, boss_id)
                if result:
                    scores.append(result.score())

            if scores:
                avg_score = sum(scores) / len(scores)
                if avg_score > best_avg_score:
                    best_avg_score = avg_score
                    best_equipment = equipment

        return best_equipment, best_avg_score


class MultiBossEquipmentAnalyzer:
    """Analyze equipment performance across multiple bosses"""

    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.eq_db = get_equipment_db()
        self.stat_db = get_stat_db()
        self.simulator = CombatSimulator(verbose=False)

    def get_equipment_combinations(self, character_id: str) -> List[EquipmentSetup]:
        """Get all valid equipment combinations for a character"""
        char_stats = self.stat_db.get_character(character_id)
        if not char_stats:
            return []

        class_type = char_stats.class_type
        weapons = self.eq_db.get_weapons_for_class(class_type)
        armor_groups = self.eq_db.get_armor_groups_for_class(class_type)

        combinations = []

        # Naked option
        combinations.append(EquipmentSetup(
            weapon_id=None,
            weapon_name="No Weapon",
            armor_group_id=None,
            armor_group_name="No Armor"
        ))

        # Weapon only
        for weapon in weapons:
            combinations.append(EquipmentSetup(
                weapon_id=weapon.item_id,
                weapon_name=weapon.item_name,
                armor_group_id=None,
                armor_group_name="No Armor"
            ))

        # Armor only
        for armor_group in armor_groups:
            combinations.append(EquipmentSetup(
                weapon_id=None,
                weapon_name="No Weapon",
                armor_group_id=armor_group.group_id,
                armor_group_name=armor_group.group_name
            ))

        # Full equipment (weapon + armor)
        for weapon in weapons:
            for armor_group in armor_groups:
                combinations.append(EquipmentSetup(
                    weapon_id=weapon.item_id,
                    weapon_name=weapon.item_name,
                    armor_group_id=armor_group.group_id,
                    armor_group_name=armor_group.group_name
                ))

        return combinations

    def test_equipment_vs_boss(
        self,
        character_id: str,
        equipment: EquipmentSetup,
        boss_id: str,
        ai_skill: float,
        num_battles: int
    ) -> BossTestResult:
        """Test a single equipment setup against a single boss"""
        logs = self.simulator.run_batch(
            character_id=character_id,
            monster_id=boss_id,
            ai_skill=ai_skill,
            num_battles=num_battles,
            show_progress=False,
            weapon_id=equipment.weapon_id,
            armor_group_id=equipment.armor_group_id
        )

        stats = self.simulator.get_statistics(logs)

        # Get boss name
        boss_stats = self.stat_db.get_monster(boss_id)
        boss_name = boss_stats.monster_name if boss_stats else boss_id

        return BossTestResult(
            equipment=equipment,
            boss_id=boss_id,
            boss_name=boss_name,
            win_rate=stats['win_rate'],
            avg_combat_time=stats['avg_combat_time'],
            avg_player_hp=stats['avg_player_hp'],
            avg_attacks=stats['avg_attacks'],
            total_battles=stats['total_battles']
        )

    def analyze_character_vs_bosses(
        self,
        character_id: str,
        boss_ids: List[str],
        ai_skill: float = 0.85,
        num_battles_per_test: int = 50,
        show_progress: bool = True
    ) -> AnalysisResult:
        """
        Analyze all equipment combinations for a character against multiple bosses

        Args:
            character_id: Character to test
            boss_ids: List of boss IDs to test against
            ai_skill: AI skill level
            num_battles_per_test: Number of battles per equipment-boss combination
            show_progress: Show progress updates

        Returns:
            AnalysisResult with complete matrix of results
        """
        # Get character info
        char_stats = self.stat_db.get_character(character_id)
        if not char_stats:
            raise ValueError(f"Character {character_id} not found")

        character_name = char_stats.character_name

        # Get equipment combinations
        equipment_setups = self.get_equipment_combinations(character_id)
        if not equipment_setups:
            raise ValueError(f"No equipment combinations found for {character_id}")

        # Get boss names
        boss_names = []
        for boss_id in boss_ids:
            boss_stats = self.stat_db.get_monster(boss_id)
            boss_names.append(boss_stats.monster_name if boss_stats else boss_id)

        if show_progress:
            print("\n" + "=" * 100)
            print(f"EQUIPMENT vs BOSSES ANALYSIS: {character_name.upper()}")
            print("=" * 100)
            print(f"Character:         {character_name}")
            print(f"Bosses to test:    {len(boss_ids)} ({', '.join(boss_names)})")
            print(f"Equipment combos:  {len(equipment_setups)}")
            print(f"Battles per test:  {num_battles_per_test}")
            print(f"Total battles:     {len(equipment_setups) * len(boss_ids) * num_battles_per_test}")
            print(f"AI Skill:          {ai_skill:.0%}")
            print()

        # Initialize results matrix
        results_matrix = {}
        total_tests = len(equipment_setups) * len(boss_ids)
        current_test = 0
        start_time = time.time()

        # Test each equipment against each boss
        for eq_idx, equipment in enumerate(equipment_setups):
            results_matrix[str(equipment)] = {}

            for boss_idx, boss_id in enumerate(boss_ids):
                current_test += 1

                if show_progress:
                    progress_pct = (current_test / total_tests) * 100
                    elapsed = time.time() - start_time
                    eta = (elapsed / current_test) * (total_tests - current_test) if current_test > 0 else 0

                    print(f"[{current_test}/{total_tests}] ({progress_pct:5.1f}%) "
                          f"{equipment.short_name():<30} vs {boss_names[boss_idx]:<20} ", end="")

                result = self.test_equipment_vs_boss(
                    character_id=character_id,
                    equipment=equipment,
                    boss_id=boss_id,
                    ai_skill=ai_skill,
                    num_battles=num_battles_per_test
                )

                results_matrix[str(equipment)][boss_id] = result

                if show_progress:
                    print(f"Win: {result.win_rate:5.1f}% | Score: {result.score():.3f} | ETA: {eta:5.0f}s")

        total_time = time.time() - start_time

        if show_progress:
            print()
            print(f"Analysis completed in {total_time:.1f}s")
            print(f"Total battles simulated: {len(equipment_setups) * len(boss_ids) * num_battles_per_test}")
            print()

        return AnalysisResult(
            character_id=character_id,
            character_name=character_name,
            boss_ids=boss_ids,
            boss_names=boss_names,
            equipment_setups=equipment_setups,
            results_matrix=results_matrix,
            total_battles=len(equipment_setups) * len(boss_ids) * num_battles_per_test,
            analysis_time=total_time
        )


class ConsoleReporter:
    """Report analysis results to console"""

    @staticmethod
    def print_summary(result: AnalysisResult):
        """Print summary of analysis"""
        print("\n" + "=" * 100)
        print(f"ANALYSIS SUMMARY: {result.character_name}")
        print("=" * 100)
        print(f"Total equipment combinations tested: {len(result.equipment_setups)}")
        print(f"Total bosses tested: {len(result.boss_ids)}")
        print(f"Total battles: {result.total_battles}")
        print(f"Analysis time: {result.analysis_time:.1f}s")
        print()

    @staticmethod
    def print_best_per_boss(result: AnalysisResult):
        """Print best equipment for each boss"""
        print("\n" + "=" * 100)
        print(f"BEST EQUIPMENT FOR EACH BOSS")
        print("=" * 100)
        print(f"{'Boss':<25} {'Best Equipment':<40} {'Win Rate':>10} {'Score':>8}")
        print("-" * 100)

        for i, boss_id in enumerate(result.boss_ids):
            best_eq, best_result = result.get_best_equipment_for_boss(boss_id)
            if best_result:
                print(f"{result.boss_names[i]:<25} {str(best_eq):<40} "
                      f"{best_result.win_rate:>9.1f}% {best_result.score():>8.3f}")

        print("=" * 100)

    @staticmethod
    def print_versatile_equipment(result: AnalysisResult, top_n: int = 5):
        """Print most versatile equipment (best average across bosses)"""
        print("\n" + "=" * 100)
        print(f"MOST VERSATILE EQUIPMENT (Top {top_n})")
        print("=" * 100)

        # Calculate average scores for all equipment
        equipment_scores = []
        for equipment in result.equipment_setups:
            scores = []
            win_rates = []
            for boss_id in result.boss_ids:
                test_result = result.get_result(equipment, boss_id)
                if test_result:
                    scores.append(test_result.score())
                    win_rates.append(test_result.win_rate)

            if scores:
                avg_score = sum(scores) / len(scores)
                avg_win_rate = sum(win_rates) / len(win_rates)
                equipment_scores.append((equipment, avg_score, avg_win_rate))

        # Sort by average score
        equipment_scores.sort(key=lambda x: x[1], reverse=True)

        print(f"{'Rank':<6} {'Equipment':<45} {'Avg Win Rate':>13} {'Avg Score':>11}")
        print("-" * 100)

        for rank, (equipment, avg_score, avg_win_rate) in enumerate(equipment_scores[:top_n], 1):
            print(f"{rank:<6} {str(equipment):<45} {avg_win_rate:>12.1f}% {avg_score:>11.3f}")

        print("=" * 100)

    @staticmethod
    def print_win_rate_matrix(result: AnalysisResult):
        """Print win rate matrix (equipment x bosses)"""
        print("\n" + "=" * 100)
        print("WIN RATE MATRIX (%)")
        print("=" * 100)

        # Header
        header = f"{'Equipment':<35}"
        for boss_name in result.boss_names:
            header += f" {boss_name[:12]:>12}"
        print(header)
        print("-" * 100)

        # Data rows
        for equipment in result.equipment_setups:
            row = f"{str(equipment)[:34]:<35}"
            for boss_id in result.boss_ids:
                test_result = result.get_result(equipment, boss_id)
                if test_result:
                    row += f" {test_result.win_rate:>11.1f}%"
                else:
                    row += f" {'N/A':>12}"
            print(row)

        print("=" * 100)


class CSVReporter:
    """Save analysis results to CSV files"""

    @staticmethod
    def save_detailed_results(result: AnalysisResult, output_dir: str = "analysis_results"):
        """Save detailed results to CSV"""
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)

        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"{result.character_id}_vs_bosses_{timestamp}.csv"
        filepath = output_path / filename

        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)

            # Header
            header = ['Equipment', 'Weapon', 'Armor']
            for boss_name in result.boss_names:
                header.extend([
                    f"{boss_name}_WinRate",
                    f"{boss_name}_AvgHP",
                    f"{boss_name}_AvgTime",
                    f"{boss_name}_Score"
                ])
            writer.writerow(header)

            # Data rows
            for equipment in result.equipment_setups:
                row = [str(equipment), equipment.weapon_name, equipment.armor_group_name]

                for boss_id in result.boss_ids:
                    test_result = result.get_result(equipment, boss_id)
                    if test_result:
                        row.extend([
                            f"{test_result.win_rate:.1f}",
                            f"{test_result.avg_player_hp:.1f}",
                            f"{test_result.avg_combat_time:.1f}",
                            f"{test_result.score():.3f}"
                        ])
                    else:
                        row.extend(['N/A', 'N/A', 'N/A', 'N/A'])

                writer.writerow(row)

        print(f"\nDetailed results saved to: {filepath}")
        return filepath


class HeatmapVisualizer:
    """Create heatmap visualizations"""

    @staticmethod
    def create_win_rate_heatmap(result: AnalysisResult, output_dir: str = "analysis_results"):
        """Create win rate heatmap"""
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)

        # Prepare data
        num_equipment = len(result.equipment_setups)
        num_bosses = len(result.boss_ids)
        win_rate_matrix = np.zeros((num_equipment, num_bosses))

        for i, equipment in enumerate(result.equipment_setups):
            for j, boss_id in enumerate(result.boss_ids):
                test_result = result.get_result(equipment, boss_id)
                if test_result:
                    win_rate_matrix[i, j] = test_result.win_rate

        # Create figure
        fig, ax = plt.subplots(figsize=(max(12, num_bosses * 1.5), max(8, num_equipment * 0.3)))

        # Create heatmap
        im = ax.imshow(win_rate_matrix, cmap='RdYlGn', aspect='auto', vmin=0, vmax=100)

        # Set ticks
        ax.set_xticks(np.arange(num_bosses))
        ax.set_yticks(np.arange(num_equipment))

        # Set labels
        ax.set_xticklabels(result.boss_names, rotation=45, ha='right')
        ax.set_yticklabels([eq.short_name() for eq in result.equipment_setups])

        # Add colorbar
        cbar = plt.colorbar(im, ax=ax)
        cbar.set_label('Win Rate (%)', rotation=270, labelpad=20)

        # Add text annotations
        for i in range(num_equipment):
            for j in range(num_bosses):
                text = ax.text(j, i, f'{win_rate_matrix[i, j]:.0f}',
                             ha="center", va="center", color="black", fontsize=8)

        # Title and labels
        ax.set_title(f'Equipment Performance vs Bosses - {result.character_name}',
                    fontsize=14, fontweight='bold', pad=20)
        ax.set_xlabel('Boss', fontsize=12, fontweight='bold')
        ax.set_ylabel('Equipment Setup', fontsize=12, fontweight='bold')

        # Adjust layout
        plt.tight_layout()

        # Save
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        filename = f"{result.character_id}_heatmap_{timestamp}.png"
        filepath = output_path / filename
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close()

        print(f"Heatmap saved to: {filepath}")
        return filepath


def interactive_menu():
    """Interactive menu for equipment vs bosses analysis"""
    stat_db = get_stat_db()

    print("\n" + "=" * 100)
    print(" " * 30 + "EQUIPMENT vs BOSSES ANALYZER")
    print("=" * 100)

    # Select character
    print("\nAVAILABLE CHARACTERS:")
    characters = stat_db.list_characters()
    for i, char_id in enumerate(characters, 1):
        char_stats = stat_db.get_character(char_id)
        print(f"  {i}. {char_stats.character_name} ({char_stats.class_type})")

    while True:
        try:
            char_choice = int(input("\nSelect character (1-{}): ".format(len(characters))))
            if 1 <= char_choice <= len(characters):
                character_id = characters[char_choice - 1]
                break
            print(f"Please enter a number between 1 and {len(characters)}")
        except ValueError:
            print("Please enter a valid number")

    # Select bosses
    print("\nAVAILABLE BOSSES:")
    all_bosses = stat_db.list_monsters()
    for i, boss_id in enumerate(all_bosses, 1):
        boss_stats = stat_db.get_monster(boss_id)
        print(f"  {i}. {boss_stats.monster_name} ({boss_stats.monster_type})")

    print("\nBOSS SELECTION OPTIONS:")
    print("  A. All bosses ({})".format(len(all_bosses)))
    print("  M. Main bosses (Cursed Knight, Fire Dragon, Ice Titan, Shadow Demon, Ancient Golem)")
    print("  C. Custom selection")

    boss_choice = input("\nSelect option (A/M/C): ").strip().upper()

    if boss_choice == 'A':
        boss_ids = all_bosses
    elif boss_choice == 'M':
        boss_ids = ["cursed_knight", "fire_dragon", "ice_titan", "shadow_demon", "ancient_golem"]
    else:
        print("\nEnter boss numbers separated by commas (e.g., 1,3,5):")
        boss_input = input("Boss numbers: ").strip()
        boss_indices = [int(x.strip()) - 1 for x in boss_input.split(',')]
        boss_ids = [all_bosses[i] for i in boss_indices if 0 <= i < len(all_bosses)]

    # AI skill level
    print("\nAI SKILL LEVEL:")
    print("  1. Easy   (60% dodge chance)")
    print("  2. Medium (75% dodge chance)")
    print("  3. Hard   (85% dodge chance)")
    print("  4. Expert (95% dodge chance)")

    skill_choice = input("\nSelect difficulty (1-4, default 3): ").strip()
    skill_map = {'1': 0.6, '2': 0.75, '3': 0.85, '4': 0.95}
    ai_skill = skill_map.get(skill_choice, 0.85)

    # Number of battles
    print("\nBATTLES PER TEST:")
    print("  1. Quick test   (20 battles) - Fast, less accurate")
    print("  2. Standard     (50 battles) - Balanced")
    print("  3. Accurate     (100 battles) - Slower, more reliable")
    print("  4. Very Accurate (200 battles) - Slowest, most reliable")

    battles_choice = input("\nSelect option (1-4, default 2): ").strip()
    battles_map = {'1': 20, '2': 50, '3': 100, '4': 200}
    num_battles = battles_map.get(battles_choice, 50)

    # Confirm
    char_stats = stat_db.get_character(character_id)
    print("\n" + "=" * 100)
    print("ANALYSIS CONFIGURATION:")
    print("=" * 100)
    print(f"Character:        {char_stats.character_name}")
    print(f"Bosses:           {len(boss_ids)} bosses")
    print(f"AI Skill:         {ai_skill:.0%}")
    print(f"Battles per test: {num_battles}")

    # Calculate equipment combinations
    analyzer = MultiBossEquipmentAnalyzer(verbose=True)
    equipment_combos = analyzer.get_equipment_combinations(character_id)
    total_battles = len(equipment_combos) * len(boss_ids) * num_battles
    estimated_time = total_battles * 0.005  # ~5ms per battle

    print(f"Equipment combos: {len(equipment_combos)}")
    print(f"Total battles:    {total_battles}")
    print(f"Estimated time:   {estimated_time:.0f}s ({estimated_time/60:.1f} min)")
    print("=" * 100)

    confirm = input("\nProceed with analysis? (y/n): ").strip().lower()
    if confirm != 'y':
        print("Analysis cancelled.")
        return

    # Run analysis
    result = analyzer.analyze_character_vs_bosses(
        character_id=character_id,
        boss_ids=boss_ids,
        ai_skill=ai_skill,
        num_battles_per_test=num_battles,
        show_progress=True
    )

    # Print reports
    ConsoleReporter.print_summary(result)
    ConsoleReporter.print_best_per_boss(result)
    ConsoleReporter.print_versatile_equipment(result, top_n=5)

    # Ask if user wants detailed matrix (can be very long)
    if len(result.equipment_setups) <= 20:
        ConsoleReporter.print_win_rate_matrix(result)
    else:
        show_matrix = input(f"\nShow full win rate matrix ({len(result.equipment_setups)} rows)? (y/n): ").strip().lower()
        if show_matrix == 'y':
            ConsoleReporter.print_win_rate_matrix(result)

    # Save results
    print("\n" + "=" * 100)
    print("SAVING RESULTS...")
    print("=" * 100)

    csv_path = CSVReporter.save_detailed_results(result)
    heatmap_path = HeatmapVisualizer.create_win_rate_heatmap(result)

    print("\n" + "=" * 100)
    print("ANALYSIS COMPLETE!")
    print("=" * 100)
    print(f"Results saved to:")
    print(f"  CSV:     {csv_path}")
    print(f"  Heatmap: {heatmap_path}")
    print("=" * 100)


def main():
    """Main entry point"""
    # Check if running with command line args (for batch mode)
    if len(sys.argv) > 1:
        print("Command line mode not yet implemented. Use interactive mode.")
        return

    # Interactive mode
    interactive_menu()


if __name__ == "__main__":
    main()
