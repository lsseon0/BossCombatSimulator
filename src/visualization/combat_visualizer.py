"""
Combat Statistics Visualizer
Visualizes combat simulation results
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from typing import List, Dict
from src.combat.combat_simulator import CombatLog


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


class CombatVisualizer:
    """Visualizes combat statistics from simulation logs"""

    @staticmethod
    def plot_win_rate_pie(stats: Dict, title: str = "Combat Results"):
        """
        Plot win rate as pie chart

        Args:
            stats: Statistics dictionary from CombatSimulator
            title: Chart title
        """
        wins = stats['wins']
        losses = stats['losses']
        timeouts = stats['timeouts']

        # Data
        sizes = [wins, losses, timeouts]
        labels = [f'Wins\n{wins}', f'Losses\n{losses}', f'Timeouts\n{timeouts}']
        colors = ['#4CAF50', '#F44336', '#FFC107']
        explode = (0.1, 0, 0)  # Explode wins slice

        # Plot
        plt.figure(figsize=(8, 8))
        plt.pie(sizes, explode=explode, labels=labels, colors=colors,
                autopct='%1.1f%%', shadow=True, startangle=90,
                textprops={'fontsize': 14, 'weight': 'bold'})
        plt.title(title, fontsize=16, fontweight='bold', pad=20)
        plt.axis('equal')
        plt.tight_layout()

    @staticmethod
    def plot_combat_time_histogram(logs: List[CombatLog], title: str = "Combat Time Distribution"):
        """
        Plot combat time distribution

        Args:
            logs: List of combat logs
            title: Chart title
        """
        # Separate by result
        win_times = [log.combat_time for log in logs if log.winner == "player"]
        loss_times = [log.combat_time for log in logs if log.winner == "boss"]

        plt.figure(figsize=(12, 6))

        # Histogram
        plt.hist(win_times, bins=20, alpha=0.6, label='Wins', color='green', edgecolor='black')
        plt.hist(loss_times, bins=20, alpha=0.6, label='Losses', color='red', edgecolor='black')

        plt.xlabel('Combat Time (seconds)', fontsize=12, fontweight='bold')
        plt.ylabel('Frequency', fontsize=12, fontweight='bold')
        plt.title(title, fontsize=14, fontweight='bold')
        plt.legend(fontsize=11)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()

    @staticmethod
    def plot_hp_comparison(logs: List[CombatLog], title: str = "HP Remaining Comparison"):
        """
        Plot HP remaining comparison (wins only)

        Args:
            logs: List of combat logs
            title: Chart title
        """
        # Filter wins only
        win_logs = [log for log in logs if log.winner == "player"]

        if not win_logs:
            print("No wins to visualize")
            return

        player_hp = [log.player_hp_percent for log in win_logs]
        boss_hp = [log.boss_hp_percent for log in win_logs]

        plt.figure(figsize=(12, 6))

        x = range(len(win_logs))
        width = 0.35

        plt.bar([i - width/2 for i in x], player_hp, width, label='Player HP', color='#4CAF50', alpha=0.8)
        plt.bar([i + width/2 for i in x], boss_hp, width, label='Boss HP', color='#F44336', alpha=0.8)

        plt.xlabel('Battle Number', fontsize=12, fontweight='bold')
        plt.ylabel('HP Remaining (%)', fontsize=12, fontweight='bold')
        plt.title(title, fontsize=14, fontweight='bold')
        plt.legend(fontsize=11)
        plt.grid(True, alpha=0.3, axis='y')
        plt.tight_layout()

    @staticmethod
    def plot_action_statistics(stats: Dict, title: str = "Average Actions per Battle"):
        """
        Plot average actions (dodges, parries, attacks)

        Args:
            stats: Statistics dictionary
            title: Chart title
        """
        actions = ['Dodges', 'Parries', 'Attacks']
        values = [
            stats['avg_dodges'],
            stats['avg_parries'],
            stats['avg_attacks']
        ]
        colors = ['#2196F3', '#FFC107', '#F44336']

        plt.figure(figsize=(10, 6))

        bars = plt.bar(actions, values, color=colors, alpha=0.8, edgecolor='black', linewidth=2)

        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.1f}',
                    ha='center', va='bottom', fontsize=14, fontweight='bold')

        plt.ylabel('Average Count', fontsize=12, fontweight='bold')
        plt.title(title, fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3, axis='y')
        plt.tight_layout()

    @staticmethod
    def plot_comprehensive_dashboard(logs: List[CombatLog], stats: Dict):
        """
        Plot comprehensive dashboard with multiple charts

        Args:
            logs: List of combat logs
            stats: Statistics dictionary
        """
        fig = plt.figure(figsize=(16, 10))
        fig.suptitle('COMBAT SIMULATION DASHBOARD', fontsize=18, fontweight='bold', y=0.98)

        # 2x2 grid
        gs = fig.add_gridspec(2, 2, hspace=0.3, wspace=0.3)

        # 1. Win Rate Pie Chart (top left)
        ax1 = fig.add_subplot(gs[0, 0])
        wins = stats['wins']
        losses = stats['losses']
        timeouts = stats['timeouts']
        sizes = [wins, losses, timeouts]
        labels = [f'Wins\n{wins}\n({stats["win_rate"]:.1f}%)',
                  f'Losses\n{losses}\n({stats["loss_rate"]:.1f}%)',
                  f'Timeouts\n{timeouts}\n({stats["timeout_rate"]:.1f}%)']
        colors = ['#4CAF50', '#F44336', '#FFC107']
        explode = (0.1, 0, 0)
        ax1.pie(sizes, explode=explode, labels=labels, colors=colors,
                autopct='', shadow=True, startangle=90, textprops={'fontsize': 10, 'weight': 'bold'})
        ax1.set_title('Combat Results', fontsize=12, fontweight='bold', pad=10)

        # 2. Combat Time Distribution (top right)
        ax2 = fig.add_subplot(gs[0, 1])
        win_times = [log.combat_time for log in logs if log.winner == "player"]
        loss_times = [log.combat_time for log in logs if log.winner == "boss"]
        if win_times:
            ax2.hist(win_times, bins=15, alpha=0.6, label='Wins', color='green', edgecolor='black')
        if loss_times:
            ax2.hist(loss_times, bins=15, alpha=0.6, label='Losses', color='red', edgecolor='black')
        ax2.set_xlabel('Combat Time (s)', fontsize=10, fontweight='bold')
        ax2.set_ylabel('Frequency', fontsize=10, fontweight='bold')
        ax2.set_title('Combat Time Distribution', fontsize=12, fontweight='bold', pad=10)
        ax2.legend(fontsize=9)
        ax2.grid(True, alpha=0.3)

        # 3. Average Actions (bottom left)
        ax3 = fig.add_subplot(gs[1, 0])
        actions = ['Dodges', 'Parries', 'Attacks']
        values = [stats['avg_dodges'], stats['avg_parries'], stats['avg_attacks']]
        colors_bar = ['#2196F3', '#FFC107', '#F44336']
        bars = ax3.bar(actions, values, color=colors_bar, alpha=0.8, edgecolor='black', linewidth=2)
        for bar in bars:
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.1f}', ha='center', va='bottom', fontsize=10, fontweight='bold')
        ax3.set_ylabel('Average Count', fontsize=10, fontweight='bold')
        ax3.set_title('Average Actions per Battle', fontsize=12, fontweight='bold', pad=10)
        ax3.grid(True, alpha=0.3, axis='y')

        # 4. HP Statistics (bottom right)
        ax4 = fig.add_subplot(gs[1, 1])
        hp_labels = ['Player HP\n(avg)', 'Boss HP\n(avg)', 'Combat Time\n(avg)']
        hp_values = [stats['avg_player_hp'], stats['avg_boss_hp'], stats['avg_combat_time'] / 3]  # Scale time for viz
        hp_colors = ['#4CAF50', '#F44336', '#2196F3']
        bars2 = ax4.bar(hp_labels, hp_values, color=hp_colors, alpha=0.8, edgecolor='black', linewidth=2)

        # Annotations
        bars2[0].set_label(f"Player: {stats['avg_player_hp']:.1f}%")
        bars2[1].set_label(f"Boss: {stats['avg_boss_hp']:.1f}%")
        bars2[2].set_label(f"Time: {stats['avg_combat_time']:.1f}s")

        for i, bar in enumerate(bars2):
            height = bar.get_height()
            if i < 2:
                ax4.text(bar.get_x() + bar.get_width()/2., height,
                        f'{stats["avg_player_hp" if i == 0 else "avg_boss_hp"]:.1f}%',
                        ha='center', va='bottom', fontsize=10, fontweight='bold')
            else:
                ax4.text(bar.get_x() + bar.get_width()/2., height,
                        f'{stats["avg_combat_time"]:.1f}s',
                        ha='center', va='bottom', fontsize=10, fontweight='bold')

        ax4.set_ylabel('Value', fontsize=10, fontweight='bold')
        ax4.set_title('Average Statistics', fontsize=12, fontweight='bold', pad=10)
        ax4.grid(True, alpha=0.3, axis='y')

        plt.tight_layout()
        maximize_window()  # Maximize window for better visibility

    @staticmethod
    def show_all():
        """Show all matplotlib windows"""
        plt.show()


if __name__ == "__main__":
    # Test with dummy data
    from src.combat.combat_simulator import CombatSimulator

    print("Testing visualizer with sample data...")

    sim = CombatSimulator(verbose=False)
    logs = sim.run_batch("default_hunter", "cursed_knight", 0.85, 50, show_progress=True)
    stats = sim.get_statistics()

    sim.print_statistics()

    print("\nGenerating visualizations...")
    CombatVisualizer.plot_comprehensive_dashboard(logs, stats)
    CombatVisualizer.show_all()
