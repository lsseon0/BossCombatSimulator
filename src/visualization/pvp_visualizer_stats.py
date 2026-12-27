"""
PvP Statistics Visualizer
Visualizes PvP simulation results with charts
"""

import matplotlib.pyplot as plt
import numpy as np
from typing import List, Dict
from src.combat.pvp_simulator import PvPResult


def maximize_window():
    """Maximize the current matplotlib window (cross-platform)"""
    try:
        manager = plt.get_current_fig_manager()
        try:
            # Try Windows/TkAgg backend
            manager.window.state('zoomed')
        except:
            try:
                # Try Qt backend
                manager.window.showMaximized()
            except:
                try:
                    # Try other backends
                    manager.full_screen_toggle()
                except:
                    pass  # If all fail, just use default size
    except:
        pass


class PvPStatsVisualizer:
    """Visualizes PvP statistics from simulation results"""

    @staticmethod
    def plot_win_rate_pie(stats: Dict, p1_name: str, p2_name: str):
        """
        Plot win rate as pie chart

        Args:
            stats: Statistics dictionary from PvPSimulator
            p1_name: Player 1 name
            p2_name: Player 2 name
        """
        p1_wins = stats['p1_wins']
        p2_wins = stats['p2_wins']
        timeouts = stats['timeouts']

        # Data
        sizes = [p1_wins, p2_wins, timeouts]
        labels = [f'{p1_name}\n{p1_wins} wins', f'{p2_name}\n{p2_wins} wins', f'Timeouts\n{timeouts}']
        colors = ['#2196F3', '#F44336', '#FFC107']
        explode = (0.1 if p1_wins > p2_wins else 0, 0.1 if p2_wins > p1_wins else 0, 0)

        # Plot
        plt.figure(figsize=(8, 8))
        plt.pie(sizes, explode=explode, labels=labels, colors=colors,
                autopct='%1.1f%%', shadow=True, startangle=90,
                textprops={'fontsize': 14, 'weight': 'bold'})
        plt.title('PvP Match Results', fontsize=16, fontweight='bold', pad=20)
        plt.axis('equal')
        plt.tight_layout()

    @staticmethod
    def plot_combat_time_distribution(results: List[PvPResult], p1_name: str, p2_name: str):
        """
        Plot combat time distribution by winner

        Args:
            results: List of PvPResult
            p1_name: Player 1 name
            p2_name: Player 2 name
        """
        # Separate by winner
        p1_win_times = [r.combat_time for r in results if r.winner == "player1"]
        p2_win_times = [r.combat_time for r in results if r.winner == "player2"]
        timeout_times = [r.combat_time for r in results if r.winner == "timeout"]

        plt.figure(figsize=(12, 6))

        # Histogram
        bins = 20
        if p1_win_times:
            plt.hist(p1_win_times, bins=bins, alpha=0.6, label=f'{p1_name} Wins',
                    color='blue', edgecolor='black')
        if p2_win_times:
            plt.hist(p2_win_times, bins=bins, alpha=0.6, label=f'{p2_name} Wins',
                    color='red', edgecolor='black')
        if timeout_times:
            plt.hist(timeout_times, bins=bins, alpha=0.6, label='Timeouts',
                    color='orange', edgecolor='black')

        plt.xlabel('Combat Time (seconds)', fontsize=12, fontweight='bold')
        plt.ylabel('Frequency', fontsize=12, fontweight='bold')
        plt.title('Combat Time Distribution', fontsize=14, fontweight='bold')
        plt.legend(fontsize=11)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()

    @staticmethod
    def plot_hp_remaining_comparison(results: List[PvPResult], p1_name: str, p2_name: str):
        """
        Plot HP remaining comparison for both players

        Args:
            results: List of PvPResult
            p1_name: Player 1 name
            p2_name: Player 2 name
        """
        # Get HP remaining for all battles
        p1_hp = [r.p1_hp_remaining for r in results]
        p2_hp = [r.p2_hp_remaining for r in results]

        plt.figure(figsize=(12, 6))

        # Box plot
        data = [p1_hp, p2_hp]
        positions = [1, 2]
        bp = plt.boxplot(data, positions=positions, widths=0.6, patch_artist=True,
                         labels=[p1_name, p2_name])

        # Color boxes
        colors = ['#2196F3', '#F44336']
        for patch, color in zip(bp['boxes'], colors):
            patch.set_facecolor(color)
            patch.set_alpha(0.7)

        plt.ylabel('HP Remaining', fontsize=12, fontweight='bold')
        plt.title('HP Remaining Distribution', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3, axis='y')
        plt.tight_layout()

    @staticmethod
    def plot_damage_comparison(results: List[PvPResult], p1_name: str, p2_name: str):
        """
        Plot damage dealt comparison

        Args:
            results: List of PvPResult
            p1_name: Player 1 name
            p2_name: Player 2 name
        """
        plt.figure(figsize=(10, 6))

        # Average damage dealt (= damage taken by opponent)
        avg_p1_damage = np.mean([r.p2_damage_taken for r in results])
        avg_p2_damage = np.mean([r.p1_damage_taken for r in results])

        # Bar chart
        names = [p1_name, p2_name]
        damages = [avg_p1_damage, avg_p2_damage]
        colors = ['#2196F3', '#F44336']

        bars = plt.bar(names, damages, color=colors, alpha=0.7, edgecolor='black', linewidth=2)

        # Add value labels on bars
        for bar, damage in zip(bars, damages):
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height,
                    f'{damage:.0f}',
                    ha='center', va='bottom', fontsize=14, fontweight='bold')

        plt.ylabel('Average Damage Dealt', fontsize=12, fontweight='bold')
        plt.title('Damage Comparison', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3, axis='y')
        plt.tight_layout()

    @staticmethod
    def plot_attack_stats(results: List[PvPResult], p1_name: str, p2_name: str):
        """
        Plot attack statistics comparison

        Args:
            results: List of PvPResult
            p1_name: Player 1 name
            p2_name: Player 2 name
        """
        plt.figure(figsize=(10, 6))

        # Average attacks landed
        avg_p1_attacks = np.mean([r.p1_attacks for r in results])
        avg_p2_attacks = np.mean([r.p2_attacks for r in results])

        # Bar chart
        x = np.arange(2)
        width = 0.35

        bars1 = plt.bar(x[0], avg_p1_attacks, width, label=p1_name,
                       color='#2196F3', alpha=0.7, edgecolor='black', linewidth=2)
        bars2 = plt.bar(x[1], avg_p2_attacks, width, label=p2_name,
                       color='#F44336', alpha=0.7, edgecolor='black', linewidth=2)

        # Add value labels
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                plt.text(bar.get_x() + bar.get_width()/2., height,
                        f'{height:.1f}',
                        ha='center', va='bottom', fontsize=14, fontweight='bold')

        plt.ylabel('Average Attacks Landed', fontsize=12, fontweight='bold')
        plt.title('Attack Statistics', fontsize=14, fontweight='bold')
        plt.xticks([0, 1], [p1_name, p2_name])
        plt.grid(True, alpha=0.3, axis='y')
        plt.tight_layout()

    @staticmethod
    def plot_comprehensive_dashboard(results: List[PvPResult], stats: Dict,
                                    p1_name: str, p2_name: str):
        """
        Plot comprehensive dashboard with multiple charts

        Args:
            results: List of PvPResult
            stats: Statistics dictionary
            p1_name: Player 1 name
            p2_name: Player 2 name
        """
        # Create figure with subplots
        fig = plt.figure(figsize=(16, 10))
        fig.suptitle(f'PvP Analysis: {p1_name} vs {p2_name}',
                    fontsize=18, fontweight='bold')

        # 1. Win Rate Pie Chart
        ax1 = plt.subplot(2, 3, 1)
        p1_wins = stats['p1_wins']
        p2_wins = stats['p2_wins']
        timeouts = stats['timeouts']
        sizes = [p1_wins, p2_wins, timeouts]
        labels = [f'{p1_name}\n{p1_wins}', f'{p2_name}\n{p2_wins}', f'Timeouts\n{timeouts}']
        colors = ['#2196F3', '#F44336', '#FFC107']
        explode = (0.1 if p1_wins > p2_wins else 0, 0.1 if p2_wins > p1_wins else 0, 0)
        ax1.pie(sizes, explode=explode, labels=labels, colors=colors,
               autopct='%1.1f%%', shadow=True, startangle=90)
        ax1.set_title('Match Results', fontweight='bold')

        # 2. Combat Time Distribution
        ax2 = plt.subplot(2, 3, 2)
        p1_win_times = [r.combat_time for r in results if r.winner == "player1"]
        p2_win_times = [r.combat_time for r in results if r.winner == "player2"]
        if p1_win_times:
            ax2.hist(p1_win_times, bins=15, alpha=0.6, label=f'{p1_name} Wins', color='blue')
        if p2_win_times:
            ax2.hist(p2_win_times, bins=15, alpha=0.6, label=f'{p2_name} Wins', color='red')
        ax2.set_xlabel('Combat Time (s)')
        ax2.set_ylabel('Frequency')
        ax2.set_title('Combat Time Distribution', fontweight='bold')
        ax2.legend()
        ax2.grid(True, alpha=0.3)

        # 3. HP Remaining Box Plot
        ax3 = plt.subplot(2, 3, 3)
        p1_hp = [r.p1_hp_remaining for r in results]
        p2_hp = [r.p2_hp_remaining for r in results]
        bp = ax3.boxplot([p1_hp, p2_hp], labels=[p1_name, p2_name], patch_artist=True)
        bp['boxes'][0].set_facecolor('#2196F3')
        bp['boxes'][1].set_facecolor('#F44336')
        for box in bp['boxes']:
            box.set_alpha(0.7)
        ax3.set_ylabel('HP Remaining')
        ax3.set_title('HP Distribution', fontweight='bold')
        ax3.grid(True, alpha=0.3, axis='y')

        # 4. Damage Comparison
        ax4 = plt.subplot(2, 3, 4)
        avg_p1_damage = np.mean([r.p2_damage_taken for r in results])
        avg_p2_damage = np.mean([r.p1_damage_taken for r in results])
        bars = ax4.bar([p1_name, p2_name], [avg_p1_damage, avg_p2_damage],
                      color=['#2196F3', '#F44336'], alpha=0.7)
        for bar in bars:
            height = bar.get_height()
            ax4.text(bar.get_x() + bar.get_width()/2., height, f'{height:.0f}',
                    ha='center', va='bottom', fontweight='bold')
        ax4.set_ylabel('Avg Damage Dealt')
        ax4.set_title('Damage Comparison', fontweight='bold')
        ax4.grid(True, alpha=0.3, axis='y')

        # 5. Attack Stats
        ax5 = plt.subplot(2, 3, 5)
        avg_p1_attacks = np.mean([r.p1_attacks for r in results])
        avg_p2_attacks = np.mean([r.p2_attacks for r in results])
        bars = ax5.bar([p1_name, p2_name], [avg_p1_attacks, avg_p2_attacks],
                      color=['#2196F3', '#F44336'], alpha=0.7)
        for bar in bars:
            height = bar.get_height()
            ax5.text(bar.get_x() + bar.get_width()/2., height, f'{height:.1f}',
                    ha='center', va='bottom', fontweight='bold')
        ax5.set_ylabel('Avg Attacks Landed')
        ax5.set_title('Attack Statistics', fontweight='bold')
        ax5.grid(True, alpha=0.3, axis='y')

        # 6. Win Rate by Combat Time
        ax6 = plt.subplot(2, 3, 6)
        all_times = sorted([r.combat_time for r in results])
        if len(all_times) > 10:
            # Create time bins
            time_bins = np.linspace(min(all_times), max(all_times), 6)
            p1_win_rates = []
            bin_centers = []

            for i in range(len(time_bins) - 1):
                bin_results = [r for r in results if time_bins[i] <= r.combat_time < time_bins[i+1]]
                if bin_results:
                    p1_wins_in_bin = sum(1 for r in bin_results if r.winner == "player1")
                    win_rate = (p1_wins_in_bin / len(bin_results)) * 100
                    p1_win_rates.append(win_rate)
                    bin_centers.append((time_bins[i] + time_bins[i+1]) / 2)

            if bin_centers:
                ax6.plot(bin_centers, p1_win_rates, marker='o', linewidth=2, markersize=8,
                        color='#2196F3', label=f'{p1_name} Win Rate')
                ax6.axhline(y=50, color='gray', linestyle='--', alpha=0.5, label='50%')
                ax6.set_xlabel('Combat Time (s)')
                ax6.set_ylabel('Win Rate (%)')
                ax6.set_title('Win Rate vs Combat Time', fontweight='bold')
                ax6.legend()
                ax6.grid(True, alpha=0.3)
        else:
            ax6.text(0.5, 0.5, 'Not enough data\nfor time analysis',
                    ha='center', va='center', fontsize=12)
            ax6.set_title('Win Rate vs Combat Time', fontweight='bold')

        plt.tight_layout()
        maximize_window()  # Maximize window for better visibility

    @staticmethod
    def show_all():
        """Show all plots"""
        plt.show()


if __name__ == "__main__":
    print("PvP Stats Visualizer Module")
    print("Import this module to visualize PvP simulation results")
