"""
Monte Carlo Balance Simulator - Automated balance optimization
Uses Monte Carlo methods to find optimal stat configurations
"""

# --- path bootstrap: lets this tool run as `python tools/<name>.py` or `python -m tools.<name>` ---
import os as _os, sys as _sys
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.join(_ROOT, "tools"), _ROOT):
    if _p not in _sys.path:
        _sys.path.insert(0, _p)
_os.chdir(_ROOT)
# -----------------------------------------------------------------------------------------------

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict
import csv
import time
from copy import deepcopy
from concurrent.futures import ProcessPoolExecutor, as_completed
import multiprocessing as mp

from src.combat.combat_simulator import CombatSimulator
from src.data.stat_loader import get_stat_db, MonsterStats


@dataclass
class StatModification:
    """Represents a stat modification for testing"""
    max_health: float = 0
    attack_damage: float = 0
    defense: float = 0
    move_speed: float = 0
    phase2_speed_mult: float = 0
    phase2_damage_mult: float = 0
    phase3_speed_mult: float = 0
    phase3_damage_mult: float = 0

    def apply_to_stats(self, base_stats: MonsterStats) -> MonsterStats:
        """Apply modifications to base stats"""
        modified = deepcopy(base_stats)
        modified.max_health = base_stats.max_health + self.max_health
        modified.attack_damage = base_stats.attack_damage + self.attack_damage
        modified.defense = base_stats.defense + self.defense
        modified.move_speed = base_stats.move_speed + self.move_speed
        modified.phase2_speed_mult = base_stats.phase2_speed_mult + self.phase2_speed_mult
        modified.phase2_damage_mult = base_stats.phase2_damage_mult + self.phase2_damage_mult
        modified.phase3_speed_mult = base_stats.phase3_speed_mult + self.phase3_speed_mult
        modified.phase3_damage_mult = base_stats.phase3_damage_mult + self.phase3_damage_mult
        return modified


@dataclass
class BalanceResult:
    """Result from balance testing"""
    monster_id: str
    modification: StatModification
    avg_win_rate: float
    std_win_rate: float
    min_win_rate: float
    max_win_rate: float
    character_win_rates: Dict[str, float]
    score: float  # How close to target win rate
    num_tests: int

    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        result = asdict(self)
        result['modification'] = asdict(self.modification)
        return result


class MonteCarloBalancer:
    """
    Monte Carlo based balance optimizer
    Finds optimal stats to achieve target win rates
    """

    def __init__(self, target_win_rate: float = 0.60, verbose: bool = True):
        """
        Initialize balancer

        Args:
            target_win_rate: Target average win rate (0.0-1.0)
            verbose: Print progress messages
        """
        self.target_win_rate = target_win_rate
        self.verbose = verbose
        self.stat_db = get_stat_db()

    def _calculate_score(self, avg_win_rate: float, std_win_rate: float,
                        min_win_rate: float, max_win_rate: float) -> float:
        """
        Calculate how good a stat configuration is

        Args:
            avg_win_rate: Average win rate across all characters
            std_win_rate: Standard deviation of win rates
            min_win_rate: Minimum win rate among characters
            max_win_rate: Maximum win rate among characters

        Returns:
            Score (lower is better)
        """
        # Penalty for being far from target
        avg_penalty = abs(avg_win_rate - self.target_win_rate * 100) ** 2

        # Penalty for high variance (we want balanced matchups)
        variance_penalty = std_win_rate ** 2 * 0.5

        # Penalty for extreme outliers
        range_penalty = (max_win_rate - min_win_rate) * 0.3

        # Penalty if any character has 0% or 100% win rate
        extreme_penalty = 0
        if min_win_rate < 5:
            extreme_penalty += 100
        if max_win_rate > 95:
            extreme_penalty += 100

        return avg_penalty + variance_penalty + range_penalty + extreme_penalty

    def test_monster_modification(
        self,
        monster_id: str,
        modification: StatModification,
        characters: List[str],
        ai_skill: float = 0.85,
        num_battles_per_matchup: int = 20
    ) -> BalanceResult:
        """
        Test a stat modification for a monster

        Args:
            monster_id: Monster to modify
            modification: Stat modifications to apply
            characters: List of character IDs to test against
            ai_skill: AI skill level
            num_battles_per_matchup: Number of battles per character

        Returns:
            BalanceResult with performance data
        """
        # Get base stats
        base_stats = self.stat_db.get_monster(monster_id)
        if not base_stats:
            raise ValueError(f"Monster {monster_id} not found")

        # Apply modifications
        modified_stats = modification.apply_to_stats(base_stats)

        # Temporarily update monster stats in database
        original_stats = deepcopy(base_stats)
        self.stat_db.monsters[monster_id] = modified_stats

        try:
            # Test against all characters
            character_win_rates = {}
            simulator = CombatSimulator(verbose=False)

            for char_id in characters:
                logs = simulator.run_batch(
                    character_id=char_id,
                    monster_id=monster_id,
                    ai_skill=ai_skill,
                    num_battles=num_battles_per_matchup,
                    show_progress=False
                )

                stats = simulator.get_statistics(logs)
                character_win_rates[char_id] = stats['win_rate']

        finally:
            # Restore original stats
            self.stat_db.monsters[monster_id] = original_stats

        # Calculate statistics
        win_rates = list(character_win_rates.values())
        avg_win_rate = np.mean(win_rates)
        std_win_rate = np.std(win_rates)
        min_win_rate = np.min(win_rates)
        max_win_rate = np.max(win_rates)

        score = self._calculate_score(avg_win_rate, std_win_rate, min_win_rate, max_win_rate)

        return BalanceResult(
            monster_id=monster_id,
            modification=modification,
            avg_win_rate=avg_win_rate,
            std_win_rate=std_win_rate,
            min_win_rate=min_win_rate,
            max_win_rate=max_win_rate,
            character_win_rates=character_win_rates,
            score=score,
            num_tests=len(characters) * num_battles_per_matchup
        )

    def random_search(
        self,
        monster_id: str,
        num_iterations: int = 50,
        characters: Optional[List[str]] = None,
        ai_skill: float = 0.85,
        num_battles_per_matchup: int = 15,
        search_ranges: Optional[Dict[str, Tuple[float, float]]] = None
    ) -> Tuple[BalanceResult, List[BalanceResult]]:
        """
        Random search for optimal stats

        Args:
            monster_id: Monster to optimize
            num_iterations: Number of random configurations to test
            characters: Characters to test against (all if None)
            ai_skill: AI skill level
            num_battles_per_matchup: Battles per character
            search_ranges: Custom search ranges for each stat

        Returns:
            Tuple of (best_result, all_results)
        """
        if characters is None:
            characters = self.stat_db.list_characters()

        # Default search ranges (relative to base stats)
        if search_ranges is None:
            search_ranges = {
                'max_health': (-500, 500),
                'attack_damage': (-30, 30),
                'defense': (-40, 40),
                'move_speed': (-20, 20),
                'phase2_speed_mult': (-0.3, 0.3),
                'phase2_damage_mult': (-0.4, 0.4),
                'phase3_speed_mult': (-0.3, 0.3),
                'phase3_damage_mult': (-0.4, 0.4),
            }

        base_stats = self.stat_db.get_monster(monster_id)
        if not base_stats:
            raise ValueError(f"Monster {monster_id} not found")

        if self.verbose:
            print("=" * 80)
            print(f"MONTE CARLO OPTIMIZATION: {base_stats.monster_name}")
            print("=" * 80)
            print(f"Target Win Rate: {self.target_win_rate*100:.1f}%")
            print(f"Iterations: {num_iterations}")
            print(f"Characters: {len(characters)}")
            print(f"Battles per matchup: {num_battles_per_matchup}")
            print(f"Total battles: {num_iterations * len(characters) * num_battles_per_matchup}")
            print()

        results = []
        best_result = None
        start_time = time.time()

        # Test baseline (no modifications)
        if self.verbose:
            print("[0] Testing baseline (no modifications)...")

        baseline = self.test_monster_modification(
            monster_id=monster_id,
            modification=StatModification(),
            characters=characters,
            ai_skill=ai_skill,
            num_battles_per_matchup=num_battles_per_matchup
        )
        results.append(baseline)
        best_result = baseline

        if self.verbose:
            print(f"    Avg Win Rate: {baseline.avg_win_rate:.1f}% | Score: {baseline.score:.2f}")
            print()

        # Random search
        for i in range(1, num_iterations):
            # Generate random modification
            modification = StatModification(
                max_health=np.random.uniform(*search_ranges['max_health']),
                attack_damage=np.random.uniform(*search_ranges['attack_damage']),
                defense=np.random.uniform(*search_ranges['defense']),
                move_speed=np.random.uniform(*search_ranges['move_speed']),
                phase2_speed_mult=np.random.uniform(*search_ranges['phase2_speed_mult']),
                phase2_damage_mult=np.random.uniform(*search_ranges['phase2_damage_mult']),
                phase3_speed_mult=np.random.uniform(*search_ranges['phase3_speed_mult']),
                phase3_damage_mult=np.random.uniform(*search_ranges['phase3_damage_mult']),
            )

            if self.verbose:
                print(f"[{i}/{num_iterations}] Testing random configuration...")

            result = self.test_monster_modification(
                monster_id=monster_id,
                modification=modification,
                characters=characters,
                ai_skill=ai_skill,
                num_battles_per_matchup=num_battles_per_matchup
            )
            results.append(result)

            # Update best
            if result.score < best_result.score:
                best_result = result
                if self.verbose:
                    print(f"    NEW BEST! Avg Win Rate: {result.avg_win_rate:.1f}% | Score: {result.score:.2f}")
            elif self.verbose:
                print(f"    Avg Win Rate: {result.avg_win_rate:.1f}% | Score: {result.score:.2f}")

            # Progress update
            if self.verbose and i % 10 == 0:
                elapsed = time.time() - start_time
                eta = (elapsed / i) * (num_iterations - i)
                print(f"    Progress: {i}/{num_iterations} ({i/num_iterations*100:.1f}%) - ETA: {eta:.1f}s")
                print()

        total_time = time.time() - start_time

        if self.verbose:
            print()
            print("=" * 80)
            print(f"OPTIMIZATION COMPLETE ({total_time:.1f}s)")
            print("=" * 80)

        # Sort results by score
        results.sort(key=lambda r: r.score)

        return best_result, results

    def simulated_annealing(
        self,
        monster_id: str,
        num_iterations: int = 100,
        characters: Optional[List[str]] = None,
        ai_skill: float = 0.85,
        num_battles_per_matchup: int = 15,
        initial_temp: float = 100.0,
        cooling_rate: float = 0.95,
        search_ranges: Optional[Dict[str, Tuple[float, float]]] = None
    ) -> Tuple[BalanceResult, List[BalanceResult]]:
        """
        Simulated annealing optimization (more sophisticated than random search)

        Args:
            monster_id: Monster to optimize
            num_iterations: Number of iterations
            characters: Characters to test against
            ai_skill: AI skill level
            num_battles_per_matchup: Battles per character
            initial_temp: Starting temperature
            cooling_rate: Temperature decay rate
            search_ranges: Custom search ranges

        Returns:
            Tuple of (best_result, all_results)
        """
        if characters is None:
            characters = self.stat_db.list_characters()

        if search_ranges is None:
            search_ranges = {
                'max_health': (-500, 500),
                'attack_damage': (-30, 30),
                'defense': (-40, 40),
                'move_speed': (-20, 20),
                'phase2_speed_mult': (-0.3, 0.3),
                'phase2_damage_mult': (-0.4, 0.4),
                'phase3_speed_mult': (-0.3, 0.3),
                'phase3_damage_mult': (-0.4, 0.4),
            }

        base_stats = self.stat_db.get_monster(monster_id)
        if not base_stats:
            raise ValueError(f"Monster {monster_id} not found")

        if self.verbose:
            print("=" * 80)
            print(f"SIMULATED ANNEALING OPTIMIZATION: {base_stats.monster_name}")
            print("=" * 80)
            print(f"Target Win Rate: {self.target_win_rate*100:.1f}%")
            print(f"Iterations: {num_iterations}")
            print(f"Initial Temperature: {initial_temp}")
            print(f"Cooling Rate: {cooling_rate}")
            print()

        results = []
        start_time = time.time()

        # Start with baseline
        current_modification = StatModification()
        current_result = self.test_monster_modification(
            monster_id=monster_id,
            modification=current_modification,
            characters=characters,
            ai_skill=ai_skill,
            num_battles_per_matchup=num_battles_per_matchup
        )
        results.append(current_result)
        best_result = current_result

        if self.verbose:
            print(f"[0] Baseline: Avg Win Rate: {current_result.avg_win_rate:.1f}% | Score: {current_result.score:.2f}")
            print()

        temp = initial_temp

        for i in range(1, num_iterations):
            # Generate neighbor solution (small random perturbation)
            perturbation_size = temp / initial_temp  # Larger perturbations at higher temp

            neighbor_modification = StatModification(
                max_health=current_modification.max_health + np.random.normal(0, 100 * perturbation_size),
                attack_damage=current_modification.attack_damage + np.random.normal(0, 10 * perturbation_size),
                defense=current_modification.defense + np.random.normal(0, 15 * perturbation_size),
                move_speed=current_modification.move_speed + np.random.normal(0, 5 * perturbation_size),
                phase2_speed_mult=current_modification.phase2_speed_mult + np.random.normal(0, 0.1 * perturbation_size),
                phase2_damage_mult=current_modification.phase2_damage_mult + np.random.normal(0, 0.15 * perturbation_size),
                phase3_speed_mult=current_modification.phase3_speed_mult + np.random.normal(0, 0.1 * perturbation_size),
                phase3_damage_mult=current_modification.phase3_damage_mult + np.random.normal(0, 0.15 * perturbation_size),
            )

            # Clip to search ranges
            neighbor_modification.max_health = np.clip(neighbor_modification.max_health, *search_ranges['max_health'])
            neighbor_modification.attack_damage = np.clip(neighbor_modification.attack_damage, *search_ranges['attack_damage'])
            neighbor_modification.defense = np.clip(neighbor_modification.defense, *search_ranges['defense'])
            neighbor_modification.move_speed = np.clip(neighbor_modification.move_speed, *search_ranges['move_speed'])
            neighbor_modification.phase2_speed_mult = np.clip(neighbor_modification.phase2_speed_mult, *search_ranges['phase2_speed_mult'])
            neighbor_modification.phase2_damage_mult = np.clip(neighbor_modification.phase2_damage_mult, *search_ranges['phase2_damage_mult'])
            neighbor_modification.phase3_speed_mult = np.clip(neighbor_modification.phase3_speed_mult, *search_ranges['phase3_speed_mult'])
            neighbor_modification.phase3_damage_mult = np.clip(neighbor_modification.phase3_damage_mult, *search_ranges['phase3_damage_mult'])

            # Test neighbor
            neighbor_result = self.test_monster_modification(
                monster_id=monster_id,
                modification=neighbor_modification,
                characters=characters,
                ai_skill=ai_skill,
                num_battles_per_matchup=num_battles_per_matchup
            )
            results.append(neighbor_result)

            # Accept/reject based on score and temperature
            score_delta = neighbor_result.score - current_result.score

            if score_delta < 0:  # Better solution
                current_modification = neighbor_modification
                current_result = neighbor_result
                accept_reason = "BETTER"
            else:  # Worse solution - accept with probability
                acceptance_prob = np.exp(-score_delta / temp)
                if np.random.random() < acceptance_prob:
                    current_modification = neighbor_modification
                    current_result = neighbor_result
                    accept_reason = f"PROB({acceptance_prob:.3f})"
                else:
                    accept_reason = "REJECTED"

            # Update best
            if neighbor_result.score < best_result.score:
                best_result = neighbor_result
                if self.verbose:
                    print(f"[{i}] NEW BEST! Win: {neighbor_result.avg_win_rate:.1f}% | Score: {neighbor_result.score:.2f} | Temp: {temp:.2f}")
            elif self.verbose and i % 10 == 0:
                print(f"[{i}] Win: {neighbor_result.avg_win_rate:.1f}% | Score: {neighbor_result.score:.2f} | {accept_reason} | Temp: {temp:.2f}")

            # Cool down
            temp *= cooling_rate

        total_time = time.time() - start_time

        if self.verbose:
            print()
            print("=" * 80)
            print(f"OPTIMIZATION COMPLETE ({total_time:.1f}s)")
            print("=" * 80)

        results.sort(key=lambda r: r.score)
        return best_result, results

    def print_result(self, result: BalanceResult, base_stats: MonsterStats):
        """Print formatted result"""
        print("\n" + "=" * 80)
        print(f"OPTIMIZATION RESULT: {result.monster_id}")
        print("=" * 80)
        print()
        print(f"TARGET WIN RATE: {self.target_win_rate*100:.1f}%")
        print(f"ACHIEVED WIN RATE: {result.avg_win_rate:.1f}%")
        print(f"WIN RATE RANGE: {result.min_win_rate:.1f}% - {result.max_win_rate:.1f}%")
        print(f"STANDARD DEVIATION: {result.std_win_rate:.1f}%")
        print(f"SCORE: {result.score:.2f}")
        print()

        print("RECOMMENDED STAT CHANGES:")
        print("-" * 80)
        mod = result.modification
        print(f"Max Health:           {base_stats.max_health:>6.0f} -> {base_stats.max_health + mod.max_health:>6.0f}  ({mod.max_health:+.0f})")
        print(f"Attack Damage:        {base_stats.attack_damage:>6.0f} -> {base_stats.attack_damage + mod.attack_damage:>6.0f}  ({mod.attack_damage:+.0f})")
        print(f"Defense:              {base_stats.defense:>6.0f} -> {base_stats.defense + mod.defense:>6.0f}  ({mod.defense:+.0f})")
        print(f"Move Speed:           {base_stats.move_speed:>6.0f} -> {base_stats.move_speed + mod.move_speed:>6.0f}  ({mod.move_speed:+.0f})")
        print(f"Phase 2 Speed Mult:   {base_stats.phase2_speed_mult:>6.2f} -> {base_stats.phase2_speed_mult + mod.phase2_speed_mult:>6.2f}  ({mod.phase2_speed_mult:+.2f})")
        print(f"Phase 2 Damage Mult:  {base_stats.phase2_damage_mult:>6.2f} -> {base_stats.phase2_damage_mult + mod.phase2_damage_mult:>6.2f}  ({mod.phase2_damage_mult:+.2f})")
        print(f"Phase 3 Speed Mult:   {base_stats.phase3_speed_mult:>6.2f} -> {base_stats.phase3_speed_mult + mod.phase3_speed_mult:>6.2f}  ({mod.phase3_speed_mult:+.2f})")
        print(f"Phase 3 Damage Mult:  {base_stats.phase3_damage_mult:>6.2f} -> {base_stats.phase3_damage_mult + mod.phase3_damage_mult:>6.2f}  ({mod.phase3_damage_mult:+.2f})")
        print()

        print("WIN RATES BY CHARACTER:")
        print("-" * 80)
        sorted_chars = sorted(result.character_win_rates.items(), key=lambda x: x[1], reverse=True)
        for char_id, win_rate in sorted_chars:
            char = self.stat_db.get_character(char_id)
            char_name = char.character_name if char else char_id
            print(f"  {char_name:<25} {win_rate:>5.1f}%")

        print("=" * 80)

    def save_results_to_csv(self, results: List[BalanceResult], filename: str):
        """Save results to CSV file"""
        import os
        os.makedirs("logs", exist_ok=True)

        filepath = f"logs/{filename}"

        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)

            # Header
            writer.writerow([
                'monster_id', 'avg_win_rate', 'std_win_rate', 'min_win_rate', 'max_win_rate', 'score',
                'hp_mod', 'attack_mod', 'defense_mod', 'speed_mod',
                'p2_speed_mod', 'p2_dmg_mod', 'p3_speed_mod', 'p3_dmg_mod'
            ])

            # Data
            for result in results:
                writer.writerow([
                    result.monster_id,
                    f"{result.avg_win_rate:.2f}",
                    f"{result.std_win_rate:.2f}",
                    f"{result.min_win_rate:.2f}",
                    f"{result.max_win_rate:.2f}",
                    f"{result.score:.2f}",
                    f"{result.modification.max_health:.0f}",
                    f"{result.modification.attack_damage:.0f}",
                    f"{result.modification.defense:.0f}",
                    f"{result.modification.move_speed:.0f}",
                    f"{result.modification.phase2_speed_mult:.3f}",
                    f"{result.modification.phase2_damage_mult:.3f}",
                    f"{result.modification.phase3_speed_mult:.3f}",
                    f"{result.modification.phase3_damage_mult:.3f}",
                ])

        print(f"\nResults saved to: {filepath}")


if __name__ == "__main__":
    # Test the balancer
    print("=" * 80)
    print("MONTE CARLO BALANCE OPTIMIZER TEST")
    print("=" * 80)
    print()

    balancer = MonteCarloBalancer(target_win_rate=0.60, verbose=True)

    # Test on Cursed Knight
    monster_id = "cursed_knight"
    base_stats = balancer.stat_db.get_monster(monster_id)

    # Quick test with random search (fewer iterations for testing)
    print("Running random search optimization...")
    best_result, all_results = balancer.random_search(
        monster_id=monster_id,
        num_iterations=20,  # Low for quick test
        num_battles_per_matchup=10,  # Low for quick test
        ai_skill=0.85
    )

    balancer.print_result(best_result, base_stats)

    # Save results
    balancer.save_results_to_csv(all_results, f"monte_carlo_{monster_id}.csv")

    print("\n\nFor production use:")
    print("  - Increase num_iterations to 100-200")
    print("  - Increase num_battles_per_matchup to 20-30")
    print("  - Use simulated_annealing() for better results")
