"""
Combat Simulator - Fast simulation without visualization
Runs multiple battles and collects statistics
"""

import time
from typing import Dict, List
from src.data.stat_factory import create_player, create_boss
from src.ai.player_ai import PlayerAI
import os
import csv
from datetime import datetime
from contextlib import contextmanager, redirect_stdout


@contextmanager
def suppress_output():
    """Context manager to suppress stdout"""
    with open(os.devnull, 'w') as devnull:
        with redirect_stdout(devnull):
            yield


class CombatLog:
    """Single combat result log"""

    def __init__(self):
        self.character_id = ""
        self.character_name = ""
        self.monster_id = ""
        self.monster_name = ""
        self.ai_skill = 0.0

        # Result
        self.winner = ""  # "player" or "boss"
        self.combat_time = 0.0

        # Player stats
        self.player_hp_remaining = 0.0
        self.player_hp_percent = 0.0
        self.player_dodges = 0
        self.player_parries = 0
        self.player_attacks = 0
        self.player_damage_taken = 0.0

        # Boss stats
        self.boss_hp_remaining = 0.0
        self.boss_hp_percent = 0.0
        self.boss_final_phase = 1

        # Timestamp
        self.timestamp = ""

    def to_dict(self) -> Dict:
        """Convert to dictionary for CSV export"""
        return {
            'timestamp': self.timestamp,
            'character_id': self.character_id,
            'character_name': self.character_name,
            'monster_id': self.monster_id,
            'monster_name': self.monster_name,
            'ai_skill': f"{self.ai_skill:.2f}",
            'winner': self.winner,
            'combat_time': f"{self.combat_time:.2f}",
            'player_hp_remaining': f"{self.player_hp_remaining:.1f}",
            'player_hp_percent': f"{self.player_hp_percent:.1f}",
            'player_dodges': self.player_dodges,
            'player_parries': self.player_parries,
            'player_attacks': self.player_attacks,
            'player_damage_taken': f"{self.player_damage_taken:.1f}",
            'boss_hp_remaining': f"{self.boss_hp_remaining:.1f}",
            'boss_hp_percent': f"{self.boss_hp_percent:.1f}",
            'boss_final_phase': self.boss_final_phase
        }


class CombatSimulator:
    """
    Fast combat simulator without visualization
    Runs battles and collects statistics
    """

    def __init__(self, verbose=False):
        """
        Initialize simulator

        Args:
            verbose: If True, print detailed logs during simulation
        """
        self.verbose = verbose
        self.logs: List[CombatLog] = []

    def simulate_combat(
        self,
        character_id: str,
        monster_id: str,
        ai_skill: float = 0.85,
        max_time: float = 300.0,
        delta_time: float = 0.1,
        weapon_id: str = None,
        armor_group_id: str = None
    ) -> CombatLog:
        """
        Simulate a single combat

        Args:
            character_id: Character ID from CSV
            monster_id: Monster ID from CSV
            ai_skill: AI dodge chance (0.0-1.0)
            max_time: Maximum combat time in seconds
            delta_time: Simulation time step
            weapon_id: Optional weapon ID
            armor_group_id: Optional armor group ID

        Returns:
            CombatLog with combat results
        """
        # Create entities with equipment (silent mode)
        player = create_player((0, -100), character_id, weapon_id, armor_group_id, verbose=False)
        boss = create_boss((0, 150), monster_id)
        boss.set_target(player)

        # Create AI
        player_ai = PlayerAI(player, boss, dodge_chance=ai_skill)

        # Simulation loop
        time_elapsed = 0.0

        # Run simulation with optional output suppression
        def run_simulation():
            nonlocal time_elapsed
            while time_elapsed < max_time:
                # Update entities
                player_ai.update(delta_time, time_elapsed)
                player.update(delta_time)

                if boss.health > 0:
                    boss.update(delta_time)

                time_elapsed += delta_time

                # Check end conditions
                if boss.health <= 0 or player.health <= 0:
                    break

        if self.verbose:
            run_simulation()
        else:
            with suppress_output():
                run_simulation()

        # Create log
        log = CombatLog()
        log.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log.character_id = character_id
        log.character_name = player.name
        log.monster_id = monster_id
        log.monster_name = boss.name
        log.ai_skill = ai_skill

        # Result
        if boss.health <= 0:
            log.winner = "player"
        elif player.health <= 0:
            log.winner = "boss"
        else:
            log.winner = "timeout"

        log.combat_time = time_elapsed

        # Player stats
        log.player_hp_remaining = max(0, player.health)
        log.player_hp_percent = (log.player_hp_remaining / player.max_health) * 100
        log.player_dodges = player.successful_dodges
        log.player_parries = player.successful_parries
        log.player_attacks = player.attacks_landed
        log.player_damage_taken = player.damage_taken

        # Boss stats
        log.boss_hp_remaining = max(0, boss.health)
        log.boss_hp_percent = (log.boss_hp_remaining / boss.max_health) * 100
        log.boss_final_phase = boss.current_phase

        if self.verbose:
            result = "WIN" if log.winner == "player" else "LOSS" if log.winner == "boss" else "TIMEOUT"
            print(f"  [{result}] {player.name} vs {boss.name} - {time_elapsed:.1f}s")

        return log

    def run_batch(
        self,
        character_id: str,
        monster_id: str,
        ai_skill: float,
        num_battles: int,
        show_progress: bool = True,
        weapon_id: str = None,
        armor_group_id: str = None
    ) -> List[CombatLog]:
        """
        Run multiple battles

        Args:
            character_id: Character ID
            monster_id: Monster ID
            ai_skill: AI skill level
            num_battles: Number of battles to run
            show_progress: Show progress updates
            weapon_id: Optional weapon ID
            armor_group_id: Optional armor group ID

        Returns:
            List of CombatLogs
        """
        logs = []

        if show_progress:
            print(f"\nRunning {num_battles} battles...")
            print(f"  Character: {character_id}")
            print(f"  Monster: {monster_id}")
            print(f"  AI Skill: {ai_skill:.0%}")
            if weapon_id:
                print(f"  Weapon: {weapon_id}")
            if armor_group_id:
                print(f"  Armor Group: {armor_group_id}")
            print()

        start_time = time.time()

        for i in range(num_battles):
            log = self.simulate_combat(character_id, monster_id, ai_skill,
                                      weapon_id=weapon_id, armor_group_id=armor_group_id)
            logs.append(log)
            self.logs.append(log)

            if show_progress and (i + 1) % max(1, num_battles // 10) == 0:
                progress = ((i + 1) / num_battles) * 100
                elapsed = time.time() - start_time
                eta = (elapsed / (i + 1)) * (num_battles - i - 1)
                print(f"  Progress: {i+1}/{num_battles} ({progress:.0f}%) - ETA: {eta:.1f}s")

        total_time = time.time() - start_time

        if show_progress:
            print(f"\nCompleted {num_battles} battles in {total_time:.2f}s")
            print(f"  Average: {total_time/num_battles:.3f}s per battle")

        return logs

    def save_logs_to_csv(self, filename: str = None) -> str:
        """
        Save all logs to CSV file

        Args:
            filename: Output filename (auto-generated if None)

        Returns:
            Path to saved file
        """
        # Create logs directory if it doesn't exist
        os.makedirs("logs", exist_ok=True)

        # Generate filename if not provided
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"logs/combat_log_{timestamp}.csv"
        elif not filename.startswith("logs/"):
            filename = f"logs/{filename}"

        # Write CSV
        if not self.logs:
            print("Warning: No logs to save")
            return filename

        fieldnames = list(self.logs[0].to_dict().keys())

        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

            for log in self.logs:
                writer.writerow(log.to_dict())

        print(f"\nSaved {len(self.logs)} combat logs to: {filename}")
        return filename

    def get_statistics(self, logs: List[CombatLog] = None) -> Dict:
        """
        Calculate statistics from logs

        Args:
            logs: List of logs to analyze (uses all logs if None)

        Returns:
            Dictionary with statistics
        """
        if logs is None:
            logs = self.logs

        if not logs:
            return {}

        total = len(logs)
        wins = sum(1 for log in logs if log.winner == "player")
        losses = sum(1 for log in logs if log.winner == "boss")
        timeouts = sum(1 for log in logs if log.winner == "timeout")

        stats = {
            'total_battles': total,
            'wins': wins,
            'losses': losses,
            'timeouts': timeouts,
            'win_rate': (wins / total) * 100 if total > 0 else 0,
            'loss_rate': (losses / total) * 100 if total > 0 else 0,
            'timeout_rate': (timeouts / total) * 100 if total > 0 else 0,
            'avg_combat_time': sum(log.combat_time for log in logs) / total if total > 0 else 0,
            'avg_player_hp': sum(log.player_hp_percent for log in logs) / total if total > 0 else 0,
            'avg_boss_hp': sum(log.boss_hp_percent for log in logs) / total if total > 0 else 0,
            'avg_dodges': sum(log.player_dodges for log in logs) / total if total > 0 else 0,
            'avg_parries': sum(log.player_parries for log in logs) / total if total > 0 else 0,
            'avg_attacks': sum(log.player_attacks for log in logs) / total if total > 0 else 0,
        }

        return stats

    def print_statistics(self, logs: List[CombatLog] = None):
        """Print formatted statistics"""
        stats = self.get_statistics(logs)

        if not stats:
            print("No statistics available")
            return

        print("\n" + "=" * 70)
        print("COMBAT STATISTICS")
        print("=" * 70)
        print(f"Total Battles: {stats['total_battles']}")
        print()
        print(f"Results:")
        print(f"  Wins:     {stats['wins']:4d} ({stats['win_rate']:5.1f}%)")
        print(f"  Losses:   {stats['losses']:4d} ({stats['loss_rate']:5.1f}%)")
        print(f"  Timeouts: {stats['timeouts']:4d} ({stats['timeout_rate']:5.1f}%)")
        print()
        print(f"Average Combat Time: {stats['avg_combat_time']:.1f}s")
        print()
        print(f"Average Stats:")
        print(f"  Player HP Remaining: {stats['avg_player_hp']:.1f}%")
        print(f"  Boss HP Remaining:   {stats['avg_boss_hp']:.1f}%")
        print(f"  Dodges per battle:   {stats['avg_dodges']:.1f}")
        print(f"  Parries per battle:  {stats['avg_parries']:.1f}")
        print(f"  Attacks per battle:  {stats['avg_attacks']:.1f}")
        print("=" * 70)


if __name__ == "__main__":
    # Quick test
    print("=" * 70)
    print("COMBAT SIMULATOR TEST")
    print("=" * 70)

    sim = CombatSimulator(verbose=True)

    # Run 10 test battles
    logs = sim.run_batch(
        character_id="default_hunter",
        monster_id="cursed_knight",
        ai_skill=0.85,
        num_battles=10,
        show_progress=True
    )

    # Show statistics
    sim.print_statistics()

    # Save to CSV
    sim.save_logs_to_csv()
