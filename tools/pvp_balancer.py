"""
PvP Balancer - Character balance optimization for PvP
Analyzes and provides recommendations to balance character matchups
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
from typing import Dict, List, Tuple
from dataclasses import dataclass
from src.combat.pvp_simulator import PvPSimulator, PvPBalanceAnalyzer
from src.data.stat_loader import get_stat_db


@dataclass
class CharacterBalanceReport:
    """Balance report for a single character"""
    character_id: str
    character_name: str
    overall_win_rate: float
    best_matchup: Tuple[str, float]  # (opponent_name, win_rate)
    worst_matchup: Tuple[str, float]
    matchup_variance: float
    num_matchups: int
    tier: str  # "S", "A", "B", "C", "D"


class PvPBalancer:
    """
    PvP Balance Analyzer and Optimizer
    Provides insights and recommendations for character balance
    """

    def __init__(self, verbose: bool = True):
        """
        Initialize PvP balancer

        Args:
            verbose: Print progress messages
        """
        self.verbose = verbose
        self.stat_db = get_stat_db()
        self.analyzer = PvPBalanceAnalyzer(verbose=verbose)

    def analyze_balance(self, num_battles: int = 20, ai_skill: float = 0.85) -> Dict:
        """
        Analyze overall PvP balance

        Args:
            num_battles: Number of battles per matchup
            ai_skill: AI skill level

        Returns:
            Dictionary with balance analysis
        """
        if self.verbose:
            print("="*80)
            print("PVP BALANCE ANALYSIS")
            print("="*80)

        # Run matchup analysis
        matchup_stats = self.analyzer.analyze_all_matchups(
            num_battles_per_matchup=num_battles,
            ai_skill=ai_skill,
            characters=None
        )

        # Calculate character reports
        characters = self.stat_db.list_characters()
        reports = []

        for char_id in characters:
            report = self._create_character_report(char_id, matchup_stats)
            reports.append(report)

        # Sort by win rate
        reports.sort(key=lambda r: r.overall_win_rate, reverse=True)

        return {
            'reports': reports,
            'matchup_stats': matchup_stats,
            'analysis': self._analyze_tier_balance(reports)
        }

    def _create_character_report(self, char_id: str,
                                 matchup_stats: Dict) -> CharacterBalanceReport:
        """Create balance report for a character"""
        char = self.stat_db.get_character(char_id)
        char_name = char.character_name if char else char_id

        # Calculate overall win rate
        total_wins = 0
        total_battles = 0
        matchup_win_rates = []

        for (c1, c2), stats in matchup_stats.items():
            if c1 == char_id:
                total_wins += stats['p1_wins']
                total_battles += stats['total_battles']
                matchup_win_rates.append(stats['p1_win_rate'])
            elif c2 == char_id:
                total_wins += stats['p2_wins']
                total_battles += stats['total_battles']
                matchup_win_rates.append(100 - stats['p1_win_rate'])

        overall_win_rate = (total_wins / total_battles * 100) if total_battles > 0 else 0

        # Find best and worst matchups
        matchups = []
        for (c1, c2), stats in matchup_stats.items():
            if c1 == char_id:
                opponent = self.stat_db.get_character(c2)
                opp_name = opponent.character_name if opponent else c2
                matchups.append((opp_name, stats['p1_win_rate']))
            elif c2 == char_id:
                opponent = self.stat_db.get_character(c1)
                opp_name = opponent.character_name if opponent else c1
                matchups.append((opp_name, 100 - stats['p1_win_rate']))

        matchups.sort(key=lambda x: x[1], reverse=True)
        best = matchups[0] if matchups else ("None", 0)
        worst = matchups[-1] if matchups else ("None", 0)

        # Calculate variance
        variance = np.var(matchup_win_rates) if matchup_win_rates else 0

        # Assign tier
        tier = self._assign_tier(overall_win_rate)

        return CharacterBalanceReport(
            character_id=char_id,
            character_name=char_name,
            overall_win_rate=overall_win_rate,
            best_matchup=best,
            worst_matchup=worst,
            matchup_variance=variance,
            num_matchups=len(matchups),
            tier=tier
        )

    def _assign_tier(self, win_rate: float) -> str:
        """Assign tier based on win rate"""
        if win_rate >= 60:
            return "S"
        elif win_rate >= 55:
            return "A"
        elif win_rate >= 45:
            return "B"
        elif win_rate >= 40:
            return "C"
        else:
            return "D"

    def _analyze_tier_balance(self, reports: List[CharacterBalanceReport]) -> Dict:
        """Analyze tier distribution and balance"""
        tier_counts = {"S": 0, "A": 0, "B": 0, "C": 0, "D": 0}
        for report in reports:
            tier_counts[report.tier] += 1

        win_rates = [r.overall_win_rate for r in reports]
        avg_win_rate = np.mean(win_rates)
        std_win_rate = np.std(win_rates)
        min_win_rate = min(win_rates)
        max_win_rate = max(win_rates)

        # Balance assessment
        is_balanced = std_win_rate < 10 and (max_win_rate - min_win_rate) < 25

        return {
            'tier_counts': tier_counts,
            'avg_win_rate': avg_win_rate,
            'std_win_rate': std_win_rate,
            'min_win_rate': min_win_rate,
            'max_win_rate': max_win_rate,
            'is_balanced': is_balanced
        }

    def print_balance_report(self, balance_data: Dict):
        """Print comprehensive balance report"""
        reports = balance_data['reports']
        analysis = balance_data['analysis']

        print("\n" + "="*80)
        print("CHARACTER TIER LIST")
        print("="*80)
        print(f"{'Rank':<6}{'Tier':<6}{'Character':<25}{'Win Rate':<15}{'Variance':<12}")
        print("-"*80)

        for i, report in enumerate(reports, 1):
            print(f"{i:<6}{report.tier:<6}{report.character_name:<25}"
                  f"{report.overall_win_rate:>6.1f}%{'':<8}"
                  f"{report.matchup_variance:>11.1f}")

        print("\n" + "="*80)
        print("BALANCE ANALYSIS")
        print("="*80)
        print(f"Average Win Rate: {analysis['avg_win_rate']:.1f}%")
        print(f"Standard Deviation: {analysis['std_win_rate']:.1f}%")
        print(f"Win Rate Range: {analysis['min_win_rate']:.1f}% - {analysis['max_win_rate']:.1f}%")
        print()
        print("Tier Distribution:")
        for tier, count in analysis['tier_counts'].items():
            print(f"  {tier}: {count} characters")
        print()

        if analysis['is_balanced']:
            print("[VERDICT] Characters are reasonably balanced")
        else:
            print("[VERDICT] Significant balance issues detected")

        print("="*80)

        # Print problematic matchups
        self._print_problematic_matchups(reports)

    def _print_problematic_matchups(self, reports: List[CharacterBalanceReport]):
        """Print characters that need attention"""
        print("\n" + "="*80)
        print("CHARACTERS NEEDING ATTENTION")
        print("="*80)

        overpowered = [r for r in reports if r.tier in ["S"] and r.overall_win_rate >= 60]
        underpowered = [r for r in reports if r.tier in ["D", "C"] and r.overall_win_rate <= 40]

        if overpowered:
            print("\nOVERPOWERED (Consider nerfs):")
            for report in overpowered:
                print(f"  {report.character_name}: {report.overall_win_rate:.1f}% win rate")
                print(f"    Best matchup: {report.best_matchup[0]} ({report.best_matchup[1]:.0f}%)")
                print(f"    Worst matchup: {report.worst_matchup[0]} ({report.worst_matchup[1]:.0f}%)")

        if underpowered:
            print("\nUNDERPOWERED (Consider buffs):")
            for report in underpowered:
                print(f"  {report.character_name}: {report.overall_win_rate:.1f}% win rate")
                print(f"    Best matchup: {report.best_matchup[0]} ({report.best_matchup[1]:.0f}%)")
                print(f"    Worst matchup: {report.worst_matchup[0]} ({report.worst_matchup[1]:.0f}%)")

        if not overpowered and not underpowered:
            print("\nNo characters significantly out of balance!")

        print("="*80)

    def generate_recommendations(self, balance_data: Dict) -> List[Dict]:
        """
        Generate stat modification recommendations

        Args:
            balance_data: Balance analysis data

        Returns:
            List of recommendations
        """
        reports = balance_data['reports']
        recommendations = []

        for report in reports:
            if report.tier == "S" and report.overall_win_rate >= 60:
                # Nerf overpowered character
                nerf_amount = (report.overall_win_rate - 50) / 50  # Scale based on how OP
                recommendations.append({
                    'character_id': report.character_id,
                    'character_name': report.character_name,
                    'action': 'NERF',
                    'current_win_rate': report.overall_win_rate,
                    'target_win_rate': 50,
                    'suggestions': [
                        f"Reduce attack damage by {nerf_amount*10:.0f}%",
                        f"Reduce max HP by {nerf_amount*8:.0f}%",
                        f"Reduce defense by {nerf_amount*5:.0f}%"
                    ]
                })

            elif report.tier in ["D", "C"] and report.overall_win_rate <= 40:
                # Buff underpowered character
                buff_amount = (50 - report.overall_win_rate) / 50
                recommendations.append({
                    'character_id': report.character_id,
                    'character_name': report.character_name,
                    'action': 'BUFF',
                    'current_win_rate': report.overall_win_rate,
                    'target_win_rate': 50,
                    'suggestions': [
                        f"Increase attack damage by {buff_amount*10:.0f}%",
                        f"Increase max HP by {buff_amount*8:.0f}%",
                        f"Increase defense by {buff_amount*5:.0f}%"
                    ]
                })

        return recommendations

    def print_recommendations(self, recommendations: List[Dict]):
        """Print balance recommendations"""
        print("\n" + "="*80)
        print("BALANCE RECOMMENDATIONS")
        print("="*80)

        if not recommendations:
            print("\nNo changes needed - characters are balanced!")
            print("="*80)
            return

        for rec in recommendations:
            print(f"\n{rec['character_name']} - {rec['action']}")
            print(f"  Current Win Rate: {rec['current_win_rate']:.1f}%")
            print(f"  Target Win Rate: {rec['target_win_rate']:.0f}%")
            print("  Suggestions:")
            for suggestion in rec['suggestions']:
                print(f"    - {suggestion}")

        print("\n" + "="*80)
        print("Note: These are algorithmic suggestions.")
        print("Manual tuning is recommended for best results.")
        print("="*80)


if __name__ == "__main__":
    print("="*80)
    print("PVP BALANCER TEST")
    print("="*80)

    balancer = PvPBalancer(verbose=True)

    # Quick analysis with 10 battles
    balance_data = balancer.analyze_balance(num_battles=10, ai_skill=0.85)

    # Print report
    balancer.print_balance_report(balance_data)

    # Generate and print recommendations
    recommendations = balancer.generate_recommendations(balance_data)
    balancer.print_recommendations(recommendations)
