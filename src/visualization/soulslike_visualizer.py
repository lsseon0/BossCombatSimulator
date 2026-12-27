"""
Visualizer for Soulslike boss fight with player actions
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.animation import FuncAnimation
import numpy as np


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


class Camera:
    """
    Smooth camera that follows combat action with lerp (linear interpolation)
    """

    def __init__(self, view_width=400, view_height=400, smoothness=0.1):
        """
        Initialize camera

        Args:
            view_width: Width of the viewport
            view_height: Height of the viewport
            smoothness: Interpolation speed (0.0-1.0, lower = smoother/slower)
        """
        self.view_width = view_width
        self.view_height = view_height
        self.smoothness = smoothness

        # Current camera position
        self.x = 0.0
        self.y = 0.0

        # Target position (what camera wants to look at)
        self.target_x = 0.0
        self.target_y = 0.0

    def set_target(self, target_x, target_y):
        """Set the target position for camera to follow"""
        self.target_x = target_x
        self.target_y = target_y

    def update(self, delta_time=1.0):
        """
        Update camera position with smooth lerp

        Args:
            delta_time: Time step (for framerate-independent smoothing)
        """
        # Lerp (linear interpolation) toward target
        # Formula: current = current + (target - current) * smoothness
        # Use smoothness directly for smooth trailing effect
        lerp_factor = self.smoothness

        self.x += (self.target_x - self.x) * lerp_factor
        self.y += (self.target_y - self.y) * lerp_factor

    def get_bounds(self):
        """
        Get current camera bounds (for setting axis limits)

        Returns:
            (x_min, x_max, y_min, y_max)
        """
        half_width = self.view_width / 2
        half_height = self.view_height / 2

        x_min = self.x - half_width
        x_max = self.x + half_width
        y_min = self.y - half_height
        y_max = self.y + half_height

        return x_min, x_max, y_min, y_max


class SoulslikeVisualizer:
    """Visualizes Soulslike boss fight with detailed combat feedback"""

    def __init__(self, boss, player, world_size=(500, 500), camera_smoothness=0.15):
        """
        Initialize visualizer with smooth camera tracking

        Args:
            boss: Boss entity to visualize
            player: Player entity to visualize
            world_size: Size of the game world (width, height)
            camera_smoothness: Camera smoothness (0.05-0.5)
                             - 0.05-0.1: Very smooth, slow following
                             - 0.15-0.2: Balanced (recommended)
                             - 0.3-0.5: Fast, snappy following
        """
        self.boss = boss
        self.player = player
        self.world_size = world_size

        # Initialize camera system
        self.camera = Camera(
            view_width=400,
            view_height=400,
            smoothness=camera_smoothness
        )

        # Setup plot - 2x2 grid
        self.fig = plt.figure(figsize=(18, 12))
        gs = self.fig.add_gridspec(2, 2, height_ratios=[2, 1], width_ratios=[3, 2])

        # Main arena (top left, larger)
        self.ax_arena = self.fig.add_subplot(gs[0, 0])

        # Combat info (top right)
        self.ax_combat = self.fig.add_subplot(gs[0, 1])

        # Timeline (bottom left)
        self.ax_timeline = self.fig.add_subplot(gs[1, 0])

        # Stats (bottom right)
        self.ax_stats = self.fig.add_subplot(gs[1, 1])

        self.fig.suptitle('SOULSLIKE BOSS FIGHT', fontsize=18, fontweight='bold')

        # Arena setup - initial bounds (will be updated by camera)
        self.ax_arena.set_xlim(-world_size[0]//2, world_size[0]//2)
        self.ax_arena.set_ylim(-world_size[1]//2, world_size[1]//2)
        self.ax_arena.set_aspect('equal')
        self.ax_arena.grid(True, alpha=0.2, linestyle=':')
        self.ax_arena.set_title('Arena (Camera Following)', fontsize=14, fontweight='bold')
        self.ax_arena.set_facecolor('#2b2b2b')

        # Combat info setup
        self.ax_combat.axis('off')
        self.ax_combat.set_title('Combat Status', fontsize=12, fontweight='bold')

        # Timeline setup
        self.ax_timeline.set_title('Action Timeline', fontsize=10)
        self.ax_timeline.set_xlabel('Time (s)', fontsize=8)

        # Stats setup
        self.ax_stats.axis('off')
        self.ax_stats.set_title('Combat Stats', fontsize=10)

        # Data tracking
        self.time_history = []
        self.boss_action_history = []
        self.player_action_history = []
        self.events = []  # (time, event_type, description)

        # Create player marker
        self.player_plot, = self.ax_arena.plot(
            [], [], 'go', markersize=16, label='Player',
            markeredgecolor='lime', markeredgewidth=3, zorder=15
        )

        # Player state indicator (circle around player)
        self.player_state_circle = plt.Circle(
            (0, 0), 30, color='green', fill=False, linewidth=3, zorder=14
        )
        self.ax_arena.add_patch(self.player_state_circle)

        # Create boss marker
        self.boss_plot, = self.ax_arena.plot(
            [], [], 'ro', markersize=28, label=boss.name,
            markeredgecolor='darkred', markeredgewidth=3, zorder=10
        )

        # Boss telegraph indicator
        self.telegraph_circle = plt.Circle(
            (0, 0), 0, fill=True, alpha=0.3, visible=False, zorder=5
        )
        self.ax_arena.add_patch(self.telegraph_circle)

        # Boss vulnerability indicator
        self.vulnerable_indicator = plt.Circle(
            (0, 0), 50, color='yellow', fill=False, linewidth=4,
            linestyle='--', alpha=0.8, visible=False, zorder=9
        )
        self.ax_arena.add_patch(self.vulnerable_indicator)

        # Attack range
        self.attack_range_circle = plt.Circle(
            (0, 0), boss.attack_range, color='red',
            fill=False, linestyle='--', alpha=0.4, linewidth=2
        )
        self.ax_arena.add_patch(self.attack_range_circle)

        # Info texts
        self.boss_text = self.ax_arena.text(
            0, 0, '', fontsize=10, ha='center', va='bottom',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='black', alpha=0.9, edgecolor='red', linewidth=2),
            color='white', fontweight='bold', zorder=20
        )

        self.player_text = self.ax_arena.text(
            0, 0, '', fontsize=10, ha='center', va='top',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='black', alpha=0.9, edgecolor='lime', linewidth=2),
            color='white', fontweight='bold', zorder=20
        )

        # Telegraph warning
        self.telegraph_warning = self.ax_arena.text(
            0.5, 0.95, '', transform=self.ax_arena.transAxes,
            fontsize=20, ha='center', va='top',
            fontweight='bold', style='italic',
            bbox=dict(boxstyle='round', alpha=0.9),
            zorder=25
        )

        # Action feedback text (center screen)
        self.action_feedback = self.ax_arena.text(
            0.5, 0.5, '', transform=self.ax_arena.transAxes,
            fontsize=24, ha='center', va='center',
            fontweight='bold', alpha=0, zorder=30
        )
        self.action_feedback_timer = 0

        # Time text
        self.time_text = self.ax_arena.text(
            0.02, 0.98, '', transform=self.ax_arena.transAxes,
            fontsize=12, verticalalignment='top', color='white',
            bbox=dict(boxstyle='round', facecolor='black', alpha=0.8),
            fontweight='bold'
        )

        self.ax_arena.legend(loc='upper right', fontsize=9)

        plt.tight_layout()
        maximize_window()  # Maximize window for better visibility

    def update(self, time: float):
        """Update all visualization"""
        # Update player
        px, py = self.player.position
        self.player_plot.set_data([px], [py])

        # Update player state circle
        self.player_state_circle.center = (px, py)
        player_color, player_alpha = self._get_player_state_visual()
        self.player_state_circle.set_edgecolor(player_color)
        self.player_state_circle.set_alpha(player_alpha)

        # Update boss
        bx, by = self.boss.position
        self.boss_plot.set_data([bx], [by])
        self.attack_range_circle.center = (bx, by)

        # Update camera - focus on midpoint between player and boss
        midpoint_x = (px + bx) / 2.0
        midpoint_y = (py + by) / 2.0
        self.camera.set_target(midpoint_x, midpoint_y)
        self.camera.update(delta_time=0.016)  # Assume ~60fps

        # Apply camera bounds to arena
        x_min, x_max, y_min, y_max = self.camera.get_bounds()
        self.ax_arena.set_xlim(x_min, x_max)
        self.ax_arena.set_ylim(y_min, y_max)

        # Update boss telegraph
        if self.boss.current_telegraph:
            self.telegraph_circle.center = (bx, by)
            self.telegraph_circle.set_radius(self.boss.attack_range)
            self.telegraph_circle.set_color(self.boss.get_telegraph_color())
            self.telegraph_circle.set_visible(True)

            # Warning text
            danger_text = f"[!] {self.boss.current_telegraph} DANGER [!]"
            self.telegraph_warning.set_text(danger_text)
            self.telegraph_warning.get_bbox_patch().set_facecolor(self.boss.get_telegraph_color())
            self.telegraph_warning.set_visible(True)
        else:
            self.telegraph_circle.set_visible(False)
            self.telegraph_warning.set_visible(False)

        # Update vulnerability indicator
        if self.boss.is_vulnerable:
            self.vulnerable_indicator.center = (bx, by)
            self.vulnerable_indicator.set_visible(True)
        else:
            self.vulnerable_indicator.set_visible(False)

        # Update info texts
        boss_info = f"{self.boss.name}\n{self.boss.current_bt_behavior}\nHP: {self.boss.health:.0f}/{self.boss.max_health:.0f}"
        if self.boss.is_vulnerable:
            boss_info += "\n[OPENING!]"
        self.boss_text.set_position((bx, by + 40))
        self.boss_text.set_text(boss_info)

        player_hp_pct = (self.player.health / self.player.max_health) * 100
        player_stam_pct = (self.player.stamina / self.player.max_stamina) * 100
        player_info = f"{self.player.name}\n{self.player.state.value}\nHP: {player_hp_pct:.0f}% | Stam: {player_stam_pct:.0f}%"
        self.player_text.set_position((px, py - 40))
        self.player_text.set_text(player_info)

        # Update action feedback
        if self.action_feedback_timer > 0:
            self.action_feedback.set_alpha(self.action_feedback_timer / 0.8)
            self.action_feedback_timer -= 0.016  # ~60fps
        else:
            self.action_feedback.set_alpha(0)

        # Update time
        self.time_text.set_text(f'Time: {time:.1f}s\nPhase: {self.boss.current_phase}')

        # Track history
        self.time_history.append(time)
        boss_action = self.boss.current_fsm_state if self.boss.current_fsm_state else self.boss.current_bt_behavior
        self.boss_action_history.append(boss_action)
        self.player_action_history.append(self.player.state.value)

        # Update panels periodically
        if len(self.time_history) % 5 == 0:
            self._update_combat_info()
            self._update_timeline()
            self._update_stats()

        return [self.player_plot, self.boss_plot, self.boss_text, self.player_text, self.time_text]

    def _get_player_state_visual(self):
        """Get color and alpha for player state circle"""
        state_visuals = {
            'Idle': ('green', 0.3),
            'Dodging': ('cyan', 1.0),
            'Parrying': ('yellow', 1.0),
            'Attacking': ('red', 0.8),
            'Stunned': ('purple', 0.6),
            'Recovering': ('orange', 0.5)
        }
        return state_visuals.get(self.player.state.value, ('white', 0.3))

    def show_action_feedback(self, text: str, color: str = 'white'):
        """Show action feedback in center of screen"""
        self.action_feedback.set_text(text)
        self.action_feedback.set_color(color)
        self.action_feedback_timer = 0.8

    def _update_combat_info(self):
        """Update combat info panel"""
        self.ax_combat.clear()
        self.ax_combat.axis('off')
        self.ax_combat.set_title('Combat Status', fontsize=12, fontweight='bold')

        # Boss status
        boss_hp_pct = (self.boss.health / self.boss.max_health) * 100
        boss_text = f"═══ {self.boss.name} ═══\n\n"
        boss_text += f"Phase: {self.boss.current_phase}\n"
        boss_text += f"HP: {self.boss.health:.0f}/{self.boss.max_health:.0f} ({boss_hp_pct:.0f}%)\n\n"

        if self.boss.is_vulnerable:
            boss_text += "⚠️ VULNERABLE - ATTACK NOW!\n\n"
        if self.boss.current_telegraph:
            boss_text += f"Telegraph: {self.boss.current_telegraph}\n\n"

        boss_text += f"Current Action:\n{self.boss.current_fsm_state if self.boss.current_fsm_state else 'None'}\n"

        self.ax_combat.text(0.05, 0.95, boss_text, transform=self.ax_combat.transAxes,
                           fontsize=9, verticalalignment='top', family='monospace',
                           bbox=dict(boxstyle='round', facecolor='#ffcccc', alpha=0.9))

        # Player status
        player_hp_pct = (self.player.health / self.player.max_health) * 100
        player_stam_pct = (self.player.stamina / self.player.max_stamina) * 100

        player_text = f"═══ {self.player.name} ═══\n\n"
        player_text += f"HP: {self.player.health:.0f}/{self.player.max_health:.0f} ({player_hp_pct:.0f}%)\n"
        player_text += f"Stamina: {self.player.stamina:.0f}/{self.player.max_stamina:.0f} ({player_stam_pct:.0f}%)\n\n"
        player_text += f"State: {self.player.state.value}\n\n"

        if self.player.is_invincible:
            player_text += "[I-FRAMES] INVINCIBLE\n\n"

        player_text += f"Cooldowns:\n"
        player_text += f"  Dodge: {max(0, self.player.dodge_cooldown_timer):.1f}s\n"
        player_text += f"  Parry: {max(0, self.player.parry_cooldown_timer):.1f}s\n"
        player_text += f"  Attack: {max(0, self.player.attack_cooldown_timer):.1f}s\n"

        self.ax_combat.text(0.05, 0.48, player_text, transform=self.ax_combat.transAxes,
                           fontsize=9, verticalalignment='top', family='monospace',
                           bbox=dict(boxstyle='round', facecolor='#ccffcc', alpha=0.9))

    def _update_timeline(self):
        """Update action timeline"""
        self.ax_timeline.clear()
        self.ax_timeline.set_title('Action Timeline', fontsize=10)
        self.ax_timeline.set_xlabel('Time (s)', fontsize=8)

        if not self.time_history:
            return

        # Draw boss actions (top half)
        y_boss = 1.5
        self._draw_timeline_track(self.boss_action_history, y_boss, 'Boss', '#ffcccc')

        # Draw player actions (bottom half)
        y_player = 0.5
        self._draw_timeline_track(self.player_action_history, y_player, 'Player', '#ccffcc')

        self.ax_timeline.set_ylim(0, 2)
        self.ax_timeline.set_xlim(0, max(self.time_history) if self.time_history else 1)
        self.ax_timeline.set_yticks([y_player, y_boss])
        self.ax_timeline.set_yticklabels(['Player', 'Boss'])
        self.ax_timeline.grid(True, alpha=0.3, axis='x')

    def _draw_timeline_track(self, actions, y_pos, label, base_color):
        """Draw a timeline track for actions"""
        if not actions:
            return

        start_time = 0
        current_action = actions[0]

        for i, action in enumerate(actions[1:] + [None], 1):
            if action != current_action or action is None:
                end_time = self.time_history[i-1] if i-1 < len(self.time_history) else self.time_history[-1]
                duration = end_time - start_time

                rect = patches.Rectangle(
                    (start_time, y_pos - 0.3), duration, 0.6,
                    linewidth=1, edgecolor='black', facecolor=base_color, alpha=0.7
                )
                self.ax_timeline.add_patch(rect)

                if duration > 0.5:
                    label_text = current_action[:15] if current_action else "Idle"
                    self.ax_timeline.text(
                        start_time + duration/2, y_pos, label_text,
                        ha='center', va='center', fontsize=6, fontweight='bold'
                    )

                if action is not None:
                    start_time = self.time_history[i-1] if i-1 < len(self.time_history) else end_time
                    current_action = action

    def _update_stats(self):
        """Update stats panel"""
        self.ax_stats.clear()
        self.ax_stats.axis('off')
        self.ax_stats.set_title('Combat Statistics', fontsize=10)

        stats_text = self.player.get_combat_stats()
        stats_text += f"\n\nBoss Phase: {self.boss.current_phase}/3"

        self.ax_stats.text(0.05, 0.95, stats_text, transform=self.ax_stats.transAxes,
                          fontsize=10, verticalalignment='top', family='monospace',
                          bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.9))

    def show(self):
        """Display visualization"""
        plt.show()
