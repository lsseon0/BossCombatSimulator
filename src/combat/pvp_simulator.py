"""
PvP Simulator - Character vs Character combat simulation
Analyzes balance between player characters with intelligent AI
"""

import time
from typing import Dict, List, Tuple
from dataclasses import dataclass
from src.data.stat_factory import create_player
from src.data.stat_loader import get_stat_db
from src.ai.pvp_ai import create_pvp_ai
import numpy as np
from contextlib import contextmanager, redirect_stdout
import os


@contextmanager
def suppress_output():
    """Context manager to suppress stdout"""
    with open(os.devnull, 'w') as devnull:
        with redirect_stdout(devnull):
            yield


@dataclass
class PvPResult:
    """Result from a PvP match"""
    player1_id: str
    player1_name: str
    player2_id: str
    player2_name: str
    winner: str  # "player1", "player2", or "timeout"
    combat_time: float
    p1_hp_remaining: float
    p2_hp_remaining: float
    p1_attacks: int
    p2_attacks: int
    p1_damage_taken: float
    p2_damage_taken: float


class PvPSimulator:
    """Simulate character vs character combat"""

    def __init__(self, verbose: bool = False):
        """
        Initialize PvP simulator

        Args:
            verbose: Print detailed logs
        """
        self.verbose = verbose
        self.stat_db = get_stat_db()

    def simulate_pvp_match(
        self,
        char1_id: str,
        char2_id: str,
        ai_skill: float = 0.85,
        max_time: float = 120.0,
        delta_time: float = 0.1,
        weapon1_id: str = None,
        armor1_id: str = None,
        weapon2_id: str = None,
        armor2_id: str = None
    ) -> PvPResult:
        """
        Simulate a single PvP match

        Args:
            char1_id: Player 1 character ID
            char2_id: Player 2 character ID
            ai_skill: AI skill level for both players
            max_time: Maximum combat time
            delta_time: Simulation time step
            weapon1_id: Player 1 weapon
            armor1_id: Player 1 armor group
            weapon2_id: Player 2 weapon
            armor2_id: Player 2 armor group

        Returns:
            PvPResult with match outcome
        """
        # Create players
        def create_silent():
            with suppress_output():
                p1 = create_player((0, -150), char1_id, weapon1_id, armor1_id, verbose=False)
                p2 = create_player((0, 150), char2_id, weapon2_id, armor2_id, verbose=False)
            return p1, p2

        player1, player2 = create_silent()

        # Get character class names for AI playstyle
        char1 = self.stat_db.get_character(char1_id)
        char2 = self.stat_db.get_character(char2_id)
        class1_name = char1.class_type if char1 else "Hunter"
        class2_name = char2.class_type if char2 else "Warrior"

        # Create intelligent PvP AI for both players
        ai_player1 = create_pvp_ai(player1, player2, skill_level=ai_skill, class_type=class1_name)
        ai_player2 = create_pvp_ai(player2, player1, skill_level=ai_skill, class_type=class2_name)

        # Simulation loop
        time_elapsed = 0.0

        def run_simulation():
            nonlocal time_elapsed
            while time_elapsed < max_time:
                # Update AI for both players
                ai_player1.update(delta_time, time_elapsed)
                ai_player2.update(delta_time, time_elapsed)

                # Update both players
                player1.update(delta_time)
                player2.update(delta_time)

                time_elapsed += delta_time

                # Check end conditions
                if player1.health <= 0 or player2.health <= 0:
                    break

        if self.verbose:
            run_simulation()
        else:
            with suppress_output():
                run_simulation()

        # Determine winner
        if player1.health <= 0 and player2.health <= 0:
            winner = "timeout"  # Both died
        elif player1.health <= 0:
            winner = "player2"
        elif player2.health <= 0:
            winner = "player1"
        else:
            winner = "timeout"

        # Create result
        char1 = self.stat_db.get_character(char1_id)
        char2 = self.stat_db.get_character(char2_id)

        result = PvPResult(
            player1_id=char1_id,
            player1_name=char1.character_name if char1 else char1_id,
            player2_id=char2_id,
            player2_name=char2.character_name if char2 else char2_id,
            winner=winner,
            combat_time=time_elapsed,
            p1_hp_remaining=max(0, player1.health),
            p2_hp_remaining=max(0, player2.health),
            p1_attacks=player1.attacks_landed,
            p2_attacks=player2.attacks_landed,
            p1_damage_taken=player1.damage_taken,
            p2_damage_taken=player2.damage_taken
        )

        if self.verbose:
            print(f"  [{winner.upper()}] {result.player1_name} vs {result.player2_name} - {time_elapsed:.1f}s")

        return result

    def run_pvp_batch(
        self,
        char1_id: str,
        char2_id: str,
        num_battles: int = 20,
        ai_skill: float = 0.85,
        show_progress: bool = False,
        weapon1_id: str = None,
        armor1_id: str = None,
        weapon2_id: str = None,
        armor2_id: str = None
    ) -> Tuple[List[PvPResult], Dict]:
        """
        Run multiple PvP battles and calculate statistics

        Args:
            char1_id: Player 1 character ID
            char2_id: Player 2 character ID
            num_battles: Number of battles to run
            ai_skill: AI skill level
            show_progress: Show progress updates
            weapon1_id: Player 1 weapon
            armor1_id: Player 1 armor group
            weapon2_id: Player 2 weapon
            armor2_id: Player 2 armor group

        Returns:
            Tuple of (results list, statistics dict)
        """
        results = []

        if show_progress:
            char1 = self.stat_db.get_character(char1_id)
            char2 = self.stat_db.get_character(char2_id)
            print(f"\n{char1.character_name} vs {char2.character_name} ({num_battles} battles)...")

        for i in range(num_battles):
            result = self.simulate_pvp_match(
                char1_id, char2_id,
                ai_skill=ai_skill,
                weapon1_id=weapon1_id,
                armor1_id=armor1_id,
                weapon2_id=weapon2_id,
                armor2_id=armor2_id
            )
            results.append(result)

            if show_progress and (i + 1) % max(1, num_battles // 4) == 0:
                progress = ((i + 1) / num_battles) * 100
                print(f"  Progress: {i+1}/{num_battles} ({progress:.0f}%)")

        # Calculate statistics
        p1_wins = sum(1 for r in results if r.winner == "player1")
        p2_wins = sum(1 for r in results if r.winner == "player2")
        timeouts = sum(1 for r in results if r.winner == "timeout")

        stats = {
            'total_battles': num_battles,
            'p1_wins': p1_wins,
            'p2_wins': p2_wins,
            'timeouts': timeouts,
            'p1_win_rate': (p1_wins / num_battles) * 100,
            'p2_win_rate': (p2_wins / num_battles) * 100,
            'avg_combat_time': np.mean([r.combat_time for r in results]),
            'avg_p1_hp': np.mean([r.p1_hp_remaining for r in results]),
            'avg_p2_hp': np.mean([r.p2_hp_remaining for r in results]),
        }

        return results, stats


class PvPBalanceAnalyzer:
    """Analyze PvP balance across all characters"""

    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.stat_db = get_stat_db()
        self.simulator = PvPSimulator(verbose=False)

    def analyze_all_matchups(
        self,
        num_battles_per_matchup: int = 20,
        ai_skill: float = 0.85,
        characters: List[str] = None
    ) -> Dict[Tuple[str, str], Dict]:
        """
        Test all possible character matchups

        Args:
            num_battles_per_matchup: Battles per matchup
            ai_skill: AI skill level
            characters: List of character IDs (all if None)

        Returns:
            Dictionary mapping (char1, char2) -> statistics
        """
        if characters is None:
            characters = self.stat_db.list_characters()

        if self.verbose:
            print("=" * 80)
            print("PVP BALANCE ANALYSIS")
            print("=" * 80)
            print(f"Characters: {len(characters)}")
            print(f"Total matchups: {len(characters) * (len(characters) - 1) // 2}")
            print(f"Battles per matchup: {num_battles_per_matchup}")
            print(f"AI Skill: {ai_skill:.0%}")
            print()

        matchup_stats = {}
        total_matchups = len(characters) * (len(characters) - 1) // 2
        current = 0
        start_time = time.time()

        for i, char1_id in enumerate(characters):
            for char2_id in characters[i+1:]:
                current += 1

                if self.verbose:
                    char1 = self.stat_db.get_character(char1_id)
                    char2 = self.stat_db.get_character(char2_id)
                    print(f"[{current}/{total_matchups}] {char1.character_name} vs {char2.character_name}...", end=" ")

                results, stats = self.simulator.run_pvp_batch(
                    char1_id, char2_id,
                    num_battles=num_battles_per_matchup,
                    ai_skill=ai_skill,
                    show_progress=False
                )

                matchup_stats[(char1_id, char2_id)] = stats

                if self.verbose:
                    print(f"{stats['p1_win_rate']:.0f}% - {stats['p2_win_rate']:.0f}%")

        total_time = time.time() - start_time

        if self.verbose:
            print()
            print(f"Analysis complete in {total_time:.1f}s")
            print("=" * 80)

        return matchup_stats

    def print_balance_report(self, matchup_stats: Dict):
        """Print comprehensive PvP balance report"""
        characters = self.stat_db.list_characters()

        print("\n" + "=" * 80)
        print("PVP BALANCE REPORT")
        print("=" * 80)

        # Calculate overall win rate for each character
        char_win_rates = {}

        for char_id in characters:
            total_wins = 0
            total_battles = 0

            # Check as player1
            for (c1, c2), stats in matchup_stats.items():
                if c1 == char_id:
                    total_wins += stats['p1_wins']
                    total_battles += stats['total_battles']
                elif c2 == char_id:
                    total_wins += stats['p2_wins']
                    total_battles += stats['total_battles']

            if total_battles > 0:
                win_rate = (total_wins / total_battles) * 100
                char_win_rates[char_id] = win_rate

        # Print character rankings
        print("\nCHARACTER PVP RANKINGS:")
        print("-" * 80)
        print(f"{'Rank':<6}{'Character':<25}{'Win Rate':>15}{'Rating':>20}")
        print("-" * 80)

        sorted_chars = sorted(char_win_rates.items(), key=lambda x: x[1], reverse=True)

        for i, (char_id, win_rate) in enumerate(sorted_chars, 1):
            char = self.stat_db.get_character(char_id)
            char_name = char.character_name if char else char_id

            if win_rate >= 60:
                rating = "Strong"
            elif win_rate >= 40:
                rating = "Balanced"
            else:
                rating = "Weak"

            print(f"{i:<6}{char_name:<25}{win_rate:>14.1f}%{rating:>20}")

        print("=" * 80)

        # Print win rate matrix
        print("\n\nPVP WIN RATE MATRIX:")
        print("-" * 100)
        print("Each cell shows: [Row Character Win Rate vs Column Character]")
        print("-" * 100)

        # Header
        print(f"{'Character':<20}", end="")
        for char_id in characters[:8]:  # Limit to 8 for readability
            char = self.stat_db.get_character(char_id)
            char_name = (char.character_name if char else char_id)[:10]
            print(f"{char_name:>10}", end=" ")
        print()
        print("-" * 100)

        # Data rows
        for char1_id in characters[:8]:
            char1 = self.stat_db.get_character(char1_id)
            char1_name = char1.character_name if char1 else char1_id

            print(f"{char1_name:<20}", end="")

            for char2_id in characters[:8]:
                if char1_id == char2_id:
                    print(f"{'---':>10}", end=" ")
                else:
                    # Find matchup
                    win_rate = 0
                    if (char1_id, char2_id) in matchup_stats:
                        win_rate = matchup_stats[(char1_id, char2_id)]['p1_win_rate']
                    elif (char2_id, char1_id) in matchup_stats:
                        win_rate = 100 - matchup_stats[(char2_id, char1_id)]['p1_win_rate']

                    print(f"{win_rate:>9.0f}%", end=" ")

            print()

        print("=" * 100)

        # Counter picks
        print("\n\nCOUNTER PICKS (Best and Worst Matchups):")
        print("-" * 80)

        for char_id in characters:
            char = self.stat_db.get_character(char_id)
            char_name = char.character_name if char else char_id

            # Find best and worst matchups
            matchups = []

            for (c1, c2), stats in matchup_stats.items():
                if c1 == char_id:
                    opponent = self.stat_db.get_character(c2)
                    matchups.append((opponent.character_name if opponent else c2, stats['p1_win_rate']))
                elif c2 == char_id:
                    opponent = self.stat_db.get_character(c1)
                    matchups.append((opponent.character_name if opponent else c1, 100 - stats['p1_win_rate']))

            if matchups:
                matchups.sort(key=lambda x: x[1], reverse=True)
                best = matchups[0]
                worst = matchups[-1]

                print(f"\n{char_name}:")
                print(f"  Best vs:  {best[0]:<20} ({best[1]:.0f}% win rate)")
                print(f"  Worst vs: {worst[0]:<20} ({worst[1]:.0f}% win rate)")

        print("\n" + "=" * 80)


if __name__ == "__main__":
    # Quick test
    print("=" * 80)
    print("PVP SIMULATOR TEST")
    print("=" * 80)

    analyzer = PvPBalanceAnalyzer(verbose=True)

    # Test with just a few characters for speed
    test_chars = ["default_hunter", "aggressive_warrior", "defensive_knight", "nimble_rogue"]

    matchup_stats = analyzer.analyze_all_matchups(
        num_battles_per_matchup=10,
        ai_skill=0.85,
        characters=test_chars
    )

    analyzer.print_balance_report(matchup_stats)

    print("\n\nFor full analysis with all characters:")
    print("  python pvp_simulator.py")
