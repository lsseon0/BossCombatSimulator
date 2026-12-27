"""
Batch Balance Optimizer - Optimize all bosses at once
Finds optimal stats for all bosses to achieve target win rates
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
from typing import Dict, List
import pandas as pd
from monte_carlo_balancer import MonteCarloBalancer, BalanceResult
from src.data.stat_loader import get_stat_db
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np


class BatchOptimizer:
    """Optimize multiple bosses to achieve target balance"""

    def __init__(self, target_win_rate: float = 0.60, verbose: bool = True):
        """
        Initialize batch optimizer

        Args:
            target_win_rate: Target average win rate
            verbose: Print progress
        """
        self.target_win_rate = target_win_rate
        self.verbose = verbose
        self.stat_db = get_stat_db()
        self.balancer = MonteCarloBalancer(target_win_rate=target_win_rate, verbose=verbose)

    def optimize_all_bosses(
        self,
        boss_ids: List[str] = None,
        method: str = "random",  # "random" or "annealing"
        num_iterations: int = 50,
        num_battles_per_matchup: int = 15,
        ai_skill: float = 0.85
    ) -> Dict[str, BalanceResult]:
        """
        Optimize all bosses

        Args:
            boss_ids: List of boss IDs to optimize (main bosses if None)
            method: Optimization method ("random" or "annealing")
            num_iterations: Iterations per boss
            num_battles_per_matchup: Battles per character per test
            ai_skill: AI skill level

        Returns:
            Dictionary mapping boss_id -> best BalanceResult
        """
        if boss_ids is None:
            boss_ids = ['cursed_knight', 'fire_dragon', 'ice_titan', 'shadow_demon', 'ancient_golem']

        if self.verbose:
            print("\n" + "=" * 80)
            print("BATCH BALANCE OPTIMIZATION")
            print("=" * 80)
            print(f"Optimizing {len(boss_ids)} bosses")
            print(f"Method: {method}")
            print(f"Iterations per boss: {num_iterations}")
            print(f"Target win rate: {self.target_win_rate*100:.1f}%")
            print(f"AI Skill: {ai_skill:.0%}")
            print("=" * 80)
            print()

        results = {}
        total_start = time.time()

        for i, boss_id in enumerate(boss_ids, 1):
            boss = self.stat_db.get_monster(boss_id)
            boss_name = boss.monster_name if boss else boss_id

            if self.verbose:
                print(f"\n[{i}/{len(boss_ids)}] Optimizing {boss_name}...")
                print("-" * 80)

            boss_start = time.time()

            if method == "random":
                best_result, all_results = self.balancer.random_search(
                    monster_id=boss_id,
                    num_iterations=num_iterations,
                    num_battles_per_matchup=num_battles_per_matchup,
                    ai_skill=ai_skill
                )
            elif method == "annealing":
                best_result, all_results = self.balancer.simulated_annealing(
                    monster_id=boss_id,
                    num_iterations=num_iterations,
                    num_battles_per_matchup=num_battles_per_matchup,
                    ai_skill=ai_skill
                )
            else:
                raise ValueError(f"Unknown method: {method}")

            results[boss_id] = best_result

            boss_time = time.time() - boss_start

            if self.verbose:
                print(f"\nCompleted in {boss_time:.1f}s")
                print(f"Best result: {best_result.avg_win_rate:.1f}% win rate (score: {best_result.score:.2f})")

        total_time = time.time() - total_start

        if self.verbose:
            print("\n" + "=" * 80)
            print(f"ALL BOSSES OPTIMIZED ({total_time:.1f}s)")
            print("=" * 80)

        return results

    def print_optimization_summary(self, results: Dict[str, BalanceResult]):
        """Print summary of all optimizations"""
        print("\n" + "=" * 100)
        print("OPTIMIZATION SUMMARY")
        print("=" * 100)
        print(f"{'Boss':<25}{'Current Win%':>15}{'Target Win%':>15}{'Diff':>10}{'Score':>10}{'Status':>15}")
        print("-" * 100)

        for boss_id, result in results.items():
            boss = self.stat_db.get_monster(boss_id)
            boss_name = boss.monster_name if boss else boss_id

            diff = result.avg_win_rate - (self.target_win_rate * 100)

            if abs(diff) < 5:
                status = "Perfect"
            elif abs(diff) < 10:
                status = "Good"
            elif abs(diff) < 15:
                status = "Acceptable"
            else:
                status = "Needs Work"

            print(f"{boss_name:<25}{result.avg_win_rate:>14.1f}%{self.target_win_rate*100:>14.1f}%{diff:>9.1f}%{result.score:>10.2f}{status:>15}")

        print("=" * 100)

    def print_detailed_results(self, results: Dict[str, BalanceResult]):
        """Print detailed recommendations for each boss"""
        for boss_id, result in results.items():
            boss = self.stat_db.get_monster(boss_id)
            if boss:
                self.balancer.print_result(result, boss)

    def visualize_results(self, results: Dict[str, BalanceResult], save_path: str = None):
        """
        Create visualization of optimization results

        Args:
            results: Optimization results
            save_path: Path to save figure (show if None)
        """
        # Prepare data
        boss_names = []
        avg_win_rates = []
        min_win_rates = []
        max_win_rates = []
        std_win_rates = []

        for boss_id, result in results.items():
            boss = self.stat_db.get_monster(boss_id)
            boss_names.append(boss.monster_name if boss else boss_id)
            avg_win_rates.append(result.avg_win_rate)
            min_win_rates.append(result.min_win_rate)
            max_win_rates.append(result.max_win_rate)
            std_win_rates.append(result.std_win_rate)

        # Create figure
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Balance Optimization Results', fontsize=16, fontweight='bold')

        # 1. Win Rate Comparison
        ax = axes[0, 0]
        x = np.arange(len(boss_names))
        ax.bar(x, avg_win_rates, color='steelblue', alpha=0.7, label='Optimized')
        ax.axhline(y=self.target_win_rate*100, color='red', linestyle='--', label=f'Target ({self.target_win_rate*100:.0f}%)')
        ax.set_xlabel('Boss', fontweight='bold')
        ax.set_ylabel('Average Win Rate (%)', fontweight='bold')
        ax.set_title('Win Rate vs Target')
        ax.set_xticks(x)
        ax.set_xticklabels(boss_names, rotation=45, ha='right')
        ax.legend()
        ax.grid(axis='y', alpha=0.3)

        # 2. Win Rate Ranges
        ax = axes[0, 1]
        errors = [[avg - min_val for avg, min_val in zip(avg_win_rates, min_win_rates)],
                  [max_val - avg for avg, max_val in zip(avg_win_rates, max_win_rates)]]
        ax.errorbar(x, avg_win_rates, yerr=errors, fmt='o', capsize=5, capthick=2,
                   color='steelblue', ecolor='gray', markersize=8)
        ax.axhline(y=self.target_win_rate*100, color='red', linestyle='--', alpha=0.5)
        ax.fill_between([-0.5, len(boss_names)-0.5],
                        [self.target_win_rate*100-10]*2,
                        [self.target_win_rate*100+10]*2,
                        color='green', alpha=0.1, label='Acceptable Range')
        ax.set_xlabel('Boss', fontweight='bold')
        ax.set_ylabel('Win Rate Range (%)', fontweight='bold')
        ax.set_title('Win Rate Variability')
        ax.set_xticks(x)
        ax.set_xticklabels(boss_names, rotation=45, ha='right')
        ax.legend()
        ax.grid(axis='y', alpha=0.3)

        # 3. Standard Deviation
        ax = axes[1, 0]
        colors = ['green' if std < 15 else 'orange' if std < 25 else 'red' for std in std_win_rates]
        ax.bar(x, std_win_rates, color=colors, alpha=0.7)
        ax.axhline(y=15, color='green', linestyle='--', alpha=0.5, label='Good (<15%)')
        ax.axhline(y=25, color='orange', linestyle='--', alpha=0.5, label='Acceptable (<25%)')
        ax.set_xlabel('Boss', fontweight='bold')
        ax.set_ylabel('Standard Deviation (%)', fontweight='bold')
        ax.set_title('Win Rate Balance Across Characters')
        ax.set_xticks(x)
        ax.set_xticklabels(boss_names, rotation=45, ha='right')
        ax.legend()
        ax.grid(axis='y', alpha=0.3)

        # 4. Character Win Rate Heatmap
        ax = axes[1, 1]

        # Build heatmap data
        characters = self.stat_db.list_characters()
        heatmap_data = []

        for char_id in characters:
            char = self.stat_db.get_character(char_id)
            char_name = char.character_name if char else char_id
            row = []
            for boss_id in results.keys():
                win_rate = results[boss_id].character_win_rates.get(char_id, 0)
                row.append(win_rate)
            heatmap_data.append(row)

        char_names = [self.stat_db.get_character(c).character_name for c in characters]

        sns.heatmap(heatmap_data, annot=True, fmt='.0f', cmap='RdYlGn',
                   xticklabels=boss_names, yticklabels=char_names,
                   vmin=0, vmax=100, cbar_kws={'label': 'Win Rate (%)'},
                   ax=ax, linewidths=0.5)
        ax.set_title('Character vs Boss Win Rate Matrix')
        ax.set_xlabel('Boss', fontweight='bold')
        ax.set_ylabel('Character', fontweight='bold')

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f"\nVisualization saved to: {save_path}")
        else:
            plt.show()

    def export_recommendations_to_csv(self, results: Dict[str, BalanceResult], filename: str = "balance_recommendations.csv"):
        """Export stat recommendations to CSV"""
        import os
        import csv

        os.makedirs("logs", exist_ok=True)
        filepath = f"logs/{filename}"

        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)

            # Header
            writer.writerow([
                'monster_id', 'monster_name',
                'current_hp', 'recommended_hp', 'hp_change',
                'current_attack', 'recommended_attack', 'attack_change',
                'current_defense', 'recommended_defense', 'defense_change',
                'current_speed', 'recommended_speed', 'speed_change',
                'avg_win_rate', 'target_win_rate', 'score'
            ])

            # Data
            for boss_id, result in results.items():
                boss = self.stat_db.get_monster(boss_id)
                if not boss:
                    continue

                mod = result.modification

                writer.writerow([
                    boss_id,
                    boss.monster_name,
                    boss.max_health,
                    boss.max_health + mod.max_health,
                    mod.max_health,
                    boss.attack_damage,
                    boss.attack_damage + mod.attack_damage,
                    mod.attack_damage,
                    boss.defense,
                    boss.defense + mod.defense,
                    mod.defense,
                    boss.move_speed,
                    boss.move_speed + mod.move_speed,
                    mod.move_speed,
                    f"{result.avg_win_rate:.2f}",
                    f"{self.target_win_rate*100:.2f}",
                    f"{result.score:.2f}"
                ])

        print(f"\nRecommendations exported to: {filepath}")


if __name__ == "__main__":
    print("=" * 80)
    print("BATCH BALANCE OPTIMIZER")
    print("=" * 80)
    print()

    # Create optimizer
    optimizer = BatchOptimizer(target_win_rate=0.60, verbose=True)

    # Quick test (low iterations for demo)
    results = optimizer.optimize_all_bosses(
        method="random",
        num_iterations=15,  # Increase to 50-100 for production
        num_battles_per_matchup=10,  # Increase to 20-30 for production
        ai_skill=0.85
    )

    # Print summary
    optimizer.print_optimization_summary(results)

    # Export recommendations
    optimizer.export_recommendations_to_csv(results)

    # Visualize
    optimizer.visualize_results(results, save_path="logs/balance_optimization.png")

    # Print detailed results
    print("\n\nDETAILED RECOMMENDATIONS:")
    optimizer.print_detailed_results(results)

    print("\n\nBatch optimization complete!")
    print("\nFor better results:")
    print("  - Increase num_iterations to 50-100")
    print("  - Increase num_battles_per_matchup to 20-30")
    print("  - Try method='annealing' for more sophisticated optimization")
