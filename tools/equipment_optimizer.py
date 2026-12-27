"""
Equipment Optimizer - Find optimal equipment setup for each character
Tests all weapon + armor combinations and compares performance
"""

# --- path bootstrap: lets this tool run as `python tools/<name>.py` or `python -m tools.<name>` ---
import os as _os, sys as _sys
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.join(_ROOT, "tools"), _ROOT):
    if _p not in _sys.path:
        _sys.path.insert(0, _p)
_os.chdir(_ROOT)
# -----------------------------------------------------------------------------------------------

import time
from typing import Dict, List, Tuple, Optional
from src.combat.combat_simulator import CombatSimulator, CombatLog
from src.data.equipment_loader import get_equipment_db
from src.data.stat_loader import get_stat_db
from dataclasses import dataclass


@dataclass
class EquipmentSetup:
    """Single equipment configuration"""
    weapon_id: Optional[str]
    weapon_name: str
    armor_group_id: Optional[str]
    armor_group_name: str

    def __str__(self):
        return f"{self.weapon_name} + {self.armor_group_name}"


@dataclass
class OptimizationResult:
    """Result from testing one equipment setup"""
    character_id: str
    character_name: str
    equipment: EquipmentSetup
    win_rate: float
    avg_combat_time: float
    avg_player_hp: float
    avg_attacks: float
    total_battles: int

    def score(self) -> float:
        """Calculate overall score (higher is better)"""
        # Win rate is most important (70%)
        # Remaining HP after win is important (20%)
        # Speed of kill is a bonus (10%)

        win_score = self.win_rate * 0.7
        hp_score = (self.avg_player_hp / 100.0) * 0.2

        # Faster kills are better (normalize to ~30s average)
        if self.avg_combat_time > 0:
            time_score = max(0, (60 - self.avg_combat_time) / 60) * 0.1
        else:
            time_score = 0

        return win_score + hp_score + time_score


class EquipmentOptimizer:
    """Find optimal equipment for characters"""

    def __init__(self, verbose: bool = False):
        self.verbose = verbose
        self.eq_db = get_equipment_db()
        self.stat_db = get_stat_db()
        self.simulator = CombatSimulator(verbose=False)

    def get_equipment_combinations(self, character_id: str) -> List[EquipmentSetup]:
        """
        Get all valid equipment combinations for a character

        Args:
            character_id: Character ID from CSV

        Returns:
            List of EquipmentSetup objects
        """
        # Get character class
        char_stats = self.stat_db.get_character(character_id)
        if not char_stats:
            return []

        class_type = char_stats.class_type

        # Get all available weapons and armor groups
        weapons = self.eq_db.get_weapons_for_class(class_type)
        armor_groups = self.eq_db.get_armor_groups_for_class(class_type)

        # Create all combinations
        combinations = []

        # Add naked option (no equipment)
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

    def test_equipment_setup(
        self,
        character_id: str,
        equipment: EquipmentSetup,
        monster_id: str,
        ai_skill: float,
        num_battles: int
    ) -> OptimizationResult:
        """
        Test a single equipment setup

        Args:
            character_id: Character ID
            equipment: Equipment setup to test
            monster_id: Monster to fight
            ai_skill: AI skill level
            num_battles: Number of battles to simulate

        Returns:
            OptimizationResult with performance data
        """
        # Run simulations
        logs = self.simulator.run_batch(
            character_id=character_id,
            monster_id=monster_id,
            ai_skill=ai_skill,
            num_battles=num_battles,
            show_progress=False,
            weapon_id=equipment.weapon_id,
            armor_group_id=equipment.armor_group_id
        )

        # Calculate statistics
        stats = self.simulator.get_statistics(logs)

        # Get character name
        char_stats = self.stat_db.get_character(character_id)
        character_name = char_stats.character_name if char_stats else character_id

        return OptimizationResult(
            character_id=character_id,
            character_name=character_name,
            equipment=equipment,
            win_rate=stats['win_rate'],
            avg_combat_time=stats['avg_combat_time'],
            avg_player_hp=stats['avg_player_hp'],
            avg_attacks=stats['avg_attacks'],
            total_battles=stats['total_battles']
        )

    def find_best_equipment(
        self,
        character_id: str,
        monster_id: str,
        ai_skill: float,
        num_battles_per_setup: int = 20,
        show_progress: bool = True
    ) -> Tuple[OptimizationResult, List[OptimizationResult]]:
        """
        Find the best equipment setup for a character against a specific boss

        Args:
            character_id: Character ID
            monster_id: Monster ID
            ai_skill: AI skill level
            num_battles_per_setup: Number of battles to test each setup
            show_progress: Show progress updates

        Returns:
            Tuple of (best_result, all_results sorted by score)
        """
        combinations = self.get_equipment_combinations(character_id)

        if not combinations:
            print(f"No equipment combinations found for {character_id}")
            return None, []

        char_stats = self.stat_db.get_character(character_id)
        character_name = char_stats.character_name if char_stats else character_id

        if show_progress:
            print("\n" + "=" * 80)
            print(f"OPTIMIZING EQUIPMENT FOR {character_name.upper()}")
            print("=" * 80)
            print(f"Boss: {monster_id}")
            print(f"AI Skill: {ai_skill:.0%}")
            print(f"Testing {len(combinations)} equipment combinations...")
            print(f"Battles per setup: {num_battles_per_setup}")
            print()

        results = []
        start_time = time.time()

        for i, equipment in enumerate(combinations):
            if show_progress:
                progress = ((i + 1) / len(combinations)) * 100
                print(f"  [{i+1}/{len(combinations)}] Testing: {equipment}...", end="")

            result = self.test_equipment_setup(
                character_id=character_id,
                equipment=equipment,
                monster_id=monster_id,
                ai_skill=ai_skill,
                num_battles=num_battles_per_setup
            )

            results.append(result)

            if show_progress:
                print(f" Win rate: {result.win_rate:.1f}% (Score: {result.score():.3f})")

        # Sort by score (best first)
        results.sort(key=lambda r: r.score(), reverse=True)
        best_result = results[0]

        total_time = time.time() - start_time

        if show_progress:
            print()
            print(f"Completed in {total_time:.1f}s")
            print(f"Total battles: {len(combinations) * num_battles_per_setup}")
            print()

        return best_result, results

    def print_optimization_results(
        self,
        best_result: OptimizationResult,
        all_results: List[OptimizationResult],
        show_top_n: int = 5
    ):
        """Print formatted optimization results"""
        print("=" * 80)
        print(f"BEST EQUIPMENT FOR {best_result.character_name.upper()}")
        print("=" * 80)
        print()
        print(f"OPTIMAL SETUP:")
        print(f"  Weapon: {best_result.equipment.weapon_name}")
        print(f"  Armor:  {best_result.equipment.armor_group_name}")
        print()
        print(f"PERFORMANCE:")
        print(f"  Win Rate:      {best_result.win_rate:5.1f}%")
        print(f"  Avg HP Left:   {best_result.avg_player_hp:5.1f}%")
        print(f"  Avg Kill Time: {best_result.avg_combat_time:5.1f}s")
        print(f"  Avg Attacks:   {best_result.avg_attacks:5.1f}")
        print(f"  Overall Score: {best_result.score():.3f}")
        print()

        if show_top_n > 1:
            print(f"TOP {show_top_n} SETUPS:")
            print("-" * 80)
            for i, result in enumerate(all_results[:show_top_n], 1):
                print(f"{i}. {result.equipment}")
                print(f"   Win: {result.win_rate:5.1f}% | HP: {result.avg_player_hp:5.1f}% | Time: {result.avg_combat_time:5.1f}s | Score: {result.score():.3f}")

        print("=" * 80)


class CharacterComparator:
    """Compare all characters with optimal equipment"""

    def __init__(self, verbose: bool = False):
        self.verbose = verbose
        self.optimizer = EquipmentOptimizer(verbose=verbose)
        self.stat_db = get_stat_db()

    def compare_all_characters(
        self,
        monster_id: str,
        ai_skill: float,
        num_battles_per_setup: int = 20,
        show_progress: bool = True
    ) -> List[Tuple[OptimizationResult, List[OptimizationResult]]]:
        """
        Compare all characters against the same boss
        Each character is tested with their optimal equipment

        Args:
            monster_id: Monster to fight
            ai_skill: AI skill level (same for all)
            num_battles_per_setup: Battles per equipment setup
            show_progress: Show progress updates

        Returns:
            List of (best_result, all_results) for each character
        """
        all_characters = self.stat_db.list_characters()

        print("\n" + "=" * 80)
        print("COMPARING ALL CHARACTERS")
        print("=" * 80)
        print(f"Boss: {monster_id}")
        print(f"AI Skill: {ai_skill:.0%} (same for all)")
        print(f"Characters to test: {len(all_characters)}")
        print()

        character_results = []
        total_start = time.time()

        for i, character_id in enumerate(all_characters, 1):
            print(f"\n[{i}/{len(all_characters)}] Optimizing {character_id}...")
            print("-" * 80)

            best_result, all_results = self.optimizer.find_best_equipment(
                character_id=character_id,
                monster_id=monster_id,
                ai_skill=ai_skill,
                num_battles_per_setup=num_battles_per_setup,
                show_progress=show_progress
            )

            if best_result:
                character_results.append((best_result, all_results))

                if show_progress:
                    print(f"Best for {best_result.character_name}: {best_result.equipment}")
                    print(f"  Win Rate: {best_result.win_rate:.1f}% | Score: {best_result.score():.3f}")

        total_time = time.time() - total_start

        print("\n" + "=" * 80)
        print(f"All characters tested in {total_time:.1f}s")
        print("=" * 80)

        return character_results

    def print_character_comparison(
        self,
        character_results: List[Tuple[OptimizationResult, List[OptimizationResult]]]
    ):
        """Print comparison table of all characters"""
        if not character_results:
            print("No results to display")
            return

        # Sort by score (best first)
        best_results = [result[0] for result in character_results]
        best_results.sort(key=lambda r: r.score(), reverse=True)

        print("\n" + "=" * 100)
        print("CHARACTER RANKING (WITH OPTIMAL EQUIPMENT)")
        print("=" * 100)
        print(f"{'Rank':<6}{'Character':<20}{'Best Weapon':<25}{'Best Armor':<20}{'Win%':>6}{'Score':>7}")
        print("-" * 100)

        for i, result in enumerate(best_results, 1):
            print(f"{i:<6}{result.character_name:<20}{result.equipment.weapon_name:<25}{result.equipment.armor_group_name:<20}{result.win_rate:>5.1f}%{result.score():>7.3f}")

        print("=" * 100)
        print()

        # Detailed stats for top 3
        print("TOP 3 DETAILED STATS:")
        print("=" * 100)

        for i, result in enumerate(best_results[:3], 1):
            print()
            print(f"#{i} - {result.character_name}")
            print(f"  Setup:          {result.equipment}")
            print(f"  Win Rate:       {result.win_rate:5.1f}%")
            print(f"  Avg HP Left:    {result.avg_player_hp:5.1f}%")
            print(f"  Avg Kill Time:  {result.avg_combat_time:5.1f}s")
            print(f"  Avg Attacks:    {result.avg_attacks:5.1f}")
            print(f"  Overall Score:  {result.score():.3f}")

        print("=" * 100)


if __name__ == "__main__":
    # Test the optimizer
    print("=" * 80)
    print("EQUIPMENT OPTIMIZER TEST")
    print("=" * 80)

    # Test 1: Find best equipment for one character
    optimizer = EquipmentOptimizer()
    best_result, all_results = optimizer.find_best_equipment(
        character_id="default_hunter",
        monster_id="cursed_knight",
        ai_skill=0.85,
        num_battles_per_setup=10,  # Low number for quick test
        show_progress=True
    )

    if best_result:
        optimizer.print_optimization_results(best_result, all_results, show_top_n=5)

    # Test 2: Compare all characters
    print("\n\n")
    comparator = CharacterComparator()
    character_results = comparator.compare_all_characters(
        monster_id="cursed_knight",
        ai_skill=0.85,
        num_battles_per_setup=10,  # Low number for quick test
        show_progress=True
    )

    comparator.print_character_comparison(character_results)
