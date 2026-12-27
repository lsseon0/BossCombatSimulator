"""
Separate Window AI Visualizer - Independent AI decision visualization
Runs in a separate matplotlib window for better performance and readability
"""

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from src.utils.ai_decision_visualizer import AIDecisionVisualizer, BehaviorTreeVisualizer


def maximize_window(fig):
    """Maximize a specific matplotlib window (cross-platform)"""
    try:
        manager = fig.canvas.manager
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


class SeparateAIWindow:
    """
    Manages AI visualization in a separate window
    Updates at lower frequency for better performance
    """

    def __init__(self, player_ai=None, boss_ai=None, boss_bt=None,
                 player_name="Player", boss_name="Boss", update_interval=100):
        """
        Initialize separate AI visualization window

        Args:
            player_ai: Player AI controller (optional)
            boss_ai: Boss AI controller (optional)
            boss_bt: Boss behavior tree root (optional)
            player_name: Player display name
            boss_name: Boss display name
            update_interval: Update interval in ms (default 100 = 10 FPS)
        """
        self.player_ai = player_ai
        self.boss_ai = boss_ai
        self.boss_bt = boss_bt
        self.player_name = player_name
        self.boss_name = boss_name
        self.update_interval = update_interval

        # Create figure with compact size
        if player_ai and (boss_ai or boss_bt):
            # Two panels (player + boss)
            self.fig, (self.ax_player, self.ax_boss) = plt.subplots(
                1, 2, figsize=(10, 5)
            )
            self.fig.suptitle('AI Decision Visualization', fontsize=12, fontweight='bold')

            # Initialize visualizers
            self.player_viz = AIDecisionVisualizer(
                self.ax_player, player_ai, player_name, 'left'
            ) if player_ai else None

            if boss_bt:
                self.boss_viz = BehaviorTreeVisualizer(
                    self.ax_boss, boss_bt, boss_name
                )
            elif boss_ai:
                self.boss_viz = AIDecisionVisualizer(
                    self.ax_boss, boss_ai, boss_name, 'right'
                )
            else:
                self.boss_viz = None

        elif player_ai:
            # Single panel (player only)
            self.fig, self.ax_player = plt.subplots(1, 1, figsize=(7, 5))
            self.fig.suptitle(f'{player_name} AI Decision Visualization',
                            fontsize=12, fontweight='bold')
            self.player_viz = AIDecisionVisualizer(
                self.ax_player, player_ai, player_name, 'left'
            )
            self.ax_boss = None
            self.boss_viz = None

        elif boss_ai or boss_bt:
            # Single panel (boss only)
            self.fig, self.ax_boss = plt.subplots(1, 1, figsize=(7, 5))
            self.fig.suptitle(f'{boss_name} AI Visualization',
                            fontsize=12, fontweight='bold')

            if boss_bt:
                self.boss_viz = BehaviorTreeVisualizer(
                    self.ax_boss, boss_bt, boss_name
                )
            else:
                self.boss_viz = AIDecisionVisualizer(
                    self.ax_boss, boss_ai, boss_name, 'right'
                )
            self.ax_player = None
            self.player_viz = None

        # Animation object
        self.anim = None
        self.current_time = 0.0

    def update(self, frame):
        """Update visualization (called by FuncAnimation)"""
        # Update AI proxies from shared state (if using proxies)
        if hasattr(self.player_ai, 'update_from_shared_state'):
            self.player_ai.update_from_shared_state()
        if self.boss_ai and hasattr(self.boss_ai, 'update_from_shared_state'):
            self.boss_ai.update_from_shared_state()

        # Update visualizers
        if self.player_viz:
            self.player_viz.update(self.current_time)

        if self.boss_viz:
            self.boss_viz.update(self.current_time)

        self.current_time += self.update_interval / 1000.0

    def start(self):
        """Start the animation"""
        self.anim = FuncAnimation(
            self.fig,
            self.update,
            interval=self.update_interval,
            blit=False,
            cache_frame_data=False
        )

        # Position window
        manager = plt.get_current_fig_manager()
        try:
            # Try to position on the right side of screen
            manager.window.wm_geometry("+800+50")
        except:
            pass  # If positioning fails, use default

        plt.tight_layout()
        maximize_window(self.fig)  # Maximize AI window for better visibility
        plt.show(block=False)  # Non-blocking show

    def close(self):
        """Close the window"""
        if self.anim:
            self.anim.event_source.stop()
        plt.close(self.fig)


class DualAIWindow:
    """
    Manages two separate AI windows (for PvP)
    Each player gets their own large window
    """

    def __init__(self, ai1, ai2, p1_name="Player 1", p2_name="Player 2",
                 update_interval=100):
        """
        Initialize dual AI windows

        Args:
            ai1: Player 1 AI controller
            ai2: Player 2 AI controller
            p1_name: Player 1 name
            p2_name: Player 2 name
            update_interval: Update interval in ms
        """
        self.ai1 = ai1
        self.ai2 = ai2
        self.update_interval = update_interval

        # Create two separate figures (compact size)
        self.fig1 = plt.figure(figsize=(6, 5))
        self.fig1.suptitle(f'{p1_name} AI Decision Tree',
                          fontsize=12, fontweight='bold')
        self.ax1 = self.fig1.add_subplot(1, 1, 1)

        self.fig2 = plt.figure(figsize=(6, 5))
        self.fig2.suptitle(f'{p2_name} AI Decision Tree',
                          fontsize=12, fontweight='bold')
        self.ax2 = self.fig2.add_subplot(1, 1, 1)

        # Initialize visualizers
        self.viz1 = AIDecisionVisualizer(self.ax1, ai1, p1_name, 'left')
        self.viz2 = AIDecisionVisualizer(self.ax2, ai2, p2_name, 'right')

        # Animation objects
        self.anim1 = None
        self.anim2 = None
        self.current_time = 0.0

    def update1(self, frame):
        """Update player 1 visualization"""
        # Update AI proxy from shared state (if using proxy)
        if hasattr(self.ai1, 'update_from_shared_state'):
            self.ai1.update_from_shared_state()
        self.viz1.update(self.current_time)

    def update2(self, frame):
        """Update player 2 visualization"""
        # Update AI proxy from shared state (if using proxy)
        if hasattr(self.ai2, 'update_from_shared_state'):
            self.ai2.update_from_shared_state()
        self.viz2.update(self.current_time)
        self.current_time += self.update_interval / 1000.0

    def start(self):
        """Start both animations"""
        # Position windows side by side
        manager1 = self.fig1.canvas.manager
        manager2 = self.fig2.canvas.manager

        try:
            # Position first window on the right
            manager1.window.wm_geometry("+800+50")
            # Position second window below first
            manager2.window.wm_geometry("+800+600")
        except:
            pass

        # Maximize both windows
        maximize_window(self.fig1)
        maximize_window(self.fig2)

        # Start animations
        self.anim1 = FuncAnimation(
            self.fig1, self.update1,
            interval=self.update_interval,
            blit=False, cache_frame_data=False
        )

        self.anim2 = FuncAnimation(
            self.fig2, self.update2,
            interval=self.update_interval,
            blit=False, cache_frame_data=False
        )

        plt.show(block=False)

    def close(self):
        """Close both windows"""
        if self.anim1:
            self.anim1.event_source.stop()
        if self.anim2:
            self.anim2.event_source.stop()
        plt.close(self.fig1)
        plt.close(self.fig2)
