"""
Simple PvP Visualizer - Character vs Character visualization
Simplified version for PvP combat with smooth camera tracking
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.animation import FuncAnimation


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


class SimplePvPVisualizer:
    """Simple visualization for PvP combat"""

    def __init__(self, player1, player2, p1_name="Player 1", p2_name="Player 2", camera_smoothness=0.15):
        """
        Initialize PvP visualizer

        Args:
            player1: First player
            player2: Second player
            p1_name: Player 1 name
            p2_name: Player 2 name
            camera_smoothness: Camera smoothness (0.05-0.5)
        """
        self.player1 = player1
        self.player2 = player2
        self.p1_name = p1_name
        self.p2_name = p2_name

        # Initialize camera system
        self.camera = Camera(
            view_width=500,
            view_height=500,
            smoothness=camera_smoothness
        )

        # Set initial camera position to midpoint between players
        mid_x = (player1.position[0] + player2.position[0]) / 2
        mid_y = (player1.position[1] + player2.position[1]) / 2
        self.camera.x = mid_x
        self.camera.y = mid_y
        self.camera.target_x = mid_x
        self.camera.target_y = mid_y

        # Create figure
        self.fig, (self.ax_combat, self.ax_stats) = plt.subplots(2, 1, figsize=(10, 8))
        self.fig.suptitle(f"PvP: {p1_name} vs {p2_name}", fontsize=16, fontweight='bold')

        # Setup combat arena (will be updated dynamically by camera)
        self.ax_combat.set_aspect('equal')
        self.ax_combat.set_title('Combat Arena', fontweight='bold')
        self.ax_combat.grid(True, alpha=0.3)

        # Player sprites
        self.p1_sprite = patches.Circle((0, 0), 30, color='blue', alpha=0.7)
        self.p2_sprite = patches.Circle((0, 0), 30, color='red', alpha=0.7)
        self.ax_combat.add_patch(self.p1_sprite)
        self.ax_combat.add_patch(self.p2_sprite)

        # State indicators (rings around players)
        self.p1_state_ring = patches.Circle((0, 0), 40, fill=False, edgecolor='cyan', linewidth=3, alpha=0)
        self.p2_state_ring = patches.Circle((0, 0), 40, fill=False, edgecolor='orange', linewidth=3, alpha=0)
        self.ax_combat.add_patch(self.p1_state_ring)
        self.ax_combat.add_patch(self.p2_state_ring)

        # Name labels
        self.p1_label = self.ax_combat.text(0, 0, p1_name, ha='center', va='bottom',
                                            fontsize=10, fontweight='bold', color='blue')
        self.p2_label = self.ax_combat.text(0, 0, p2_name, ha='center', va='bottom',
                                            fontsize=10, fontweight='bold', color='red')

        # State text labels
        self.p1_state_text = self.ax_combat.text(0, 0, '', ha='center', va='top',
                                                 fontsize=9, color='cyan')
        self.p2_state_text = self.ax_combat.text(0, 0, '', ha='center', va='top',
                                                 fontsize=9, color='orange')

        # Setup stats panel
        self.ax_stats.set_xlim(0, 1)
        self.ax_stats.set_ylim(0, 1)
        self.ax_stats.axis('off')

        # Stats text objects
        self.stats_texts = []

        maximize_window()  # Maximize window for better visibility

    def update(self, current_time=0.0):
        """Update visualization"""
        # Update camera to follow midpoint between players
        mid_x = (self.player1.position[0] + self.player2.position[0]) / 2
        mid_y = (self.player1.position[1] + self.player2.position[1]) / 2
        self.camera.set_target(mid_x, mid_y)
        self.camera.update()

        # Update camera bounds
        x_min, x_max, y_min, y_max = self.camera.get_bounds()
        self.ax_combat.set_xlim(x_min, x_max)
        self.ax_combat.set_ylim(y_min, y_max)

        # Update player positions
        self.p1_sprite.center = (self.player1.position[0], self.player1.position[1])
        self.p2_sprite.center = (self.player2.position[0], self.player2.position[1])

        # Update labels
        self.p1_label.set_position((self.player1.position[0], self.player1.position[1] + 40))
        self.p2_label.set_position((self.player2.position[0], self.player2.position[1] + 40))

        # Update state indicators
        self._update_state_visuals(self.player1, self.p1_sprite, self.p1_state_ring,
                                   self.p1_state_text, 'blue', 'darkblue')
        self._update_state_visuals(self.player2, self.p2_sprite, self.p2_state_ring,
                                   self.p2_state_text, 'red', 'darkred')

        p1_health_pct = self.player1.health / self.player1.max_health
        p2_health_pct = self.player2.health / self.player2.max_health

        # Update stats text
        for text in self.stats_texts:
            text.remove()
        self.stats_texts.clear()

        # Player 1 stats (left side)
        y_pos = 0.9
        self.stats_texts.append(
            self.ax_stats.text(0.02, y_pos, f"{self.p1_name}", fontsize=14,
                              fontweight='bold', color='blue')
        )
        y_pos -= 0.15
        self.stats_texts.append(
            self.ax_stats.text(0.02, y_pos,
                              f"HP: {self.player1.health:.0f}/{self.player1.max_health:.0f} ({p1_health_pct*100:.0f}%)",
                              fontsize=12)
        )
        y_pos -= 0.12
        self.stats_texts.append(
            self.ax_stats.text(0.02, y_pos,
                              f"Stamina: {self.player1.stamina:.0f}/{self.player1.max_stamina:.0f}",
                              fontsize=11)
        )
        y_pos -= 0.12
        self.stats_texts.append(
            self.ax_stats.text(0.02, y_pos,
                              f"Attacks: {self.player1.attacks_landed}",
                              fontsize=10)
        )
        y_pos -= 0.10
        self.stats_texts.append(
            self.ax_stats.text(0.02, y_pos,
                              f"Dodges: {self.player1.successful_dodges}",
                              fontsize=10)
        )

        # Player 2 stats (right side)
        y_pos = 0.9
        self.stats_texts.append(
            self.ax_stats.text(0.52, y_pos, f"{self.p2_name}", fontsize=14,
                              fontweight='bold', color='red')
        )
        y_pos -= 0.15
        self.stats_texts.append(
            self.ax_stats.text(0.52, y_pos,
                              f"HP: {self.player2.health:.0f}/{self.player2.max_health:.0f} ({p2_health_pct*100:.0f}%)",
                              fontsize=12)
        )
        y_pos -= 0.12
        self.stats_texts.append(
            self.ax_stats.text(0.52, y_pos,
                              f"Stamina: {self.player2.stamina:.0f}/{self.player2.max_stamina:.0f}",
                              fontsize=11)
        )
        y_pos -= 0.12
        self.stats_texts.append(
            self.ax_stats.text(0.52, y_pos,
                              f"Attacks: {self.player2.attacks_landed}",
                              fontsize=10)
        )
        y_pos -= 0.10
        self.stats_texts.append(
            self.ax_stats.text(0.52, y_pos,
                              f"Dodges: {self.player2.successful_dodges}",
                              fontsize=10)
        )

        # HP Bars
        bar_width = 0.4
        bar_height = 0.03

        # Player 1 HP bar
        hp_bar1_bg = patches.Rectangle((0.02, 0.05), bar_width, bar_height,
                                       facecolor='gray', alpha=0.3)
        hp_bar1 = patches.Rectangle((0.02, 0.05), bar_width * p1_health_pct, bar_height,
                                    facecolor='blue', alpha=0.7)
        self.ax_stats.add_patch(hp_bar1_bg)
        self.ax_stats.add_patch(hp_bar1)
        self.stats_texts.append(hp_bar1_bg)
        self.stats_texts.append(hp_bar1)

        # Player 2 HP bar
        hp_bar2_bg = patches.Rectangle((0.52, 0.05), bar_width, bar_height,
                                       facecolor='gray', alpha=0.3)
        hp_bar2 = patches.Rectangle((0.52, 0.05), bar_width * p2_health_pct, bar_height,
                                    facecolor='red', alpha=0.7)
        self.ax_stats.add_patch(hp_bar2_bg)
        self.ax_stats.add_patch(hp_bar2)
        self.stats_texts.append(hp_bar2_bg)
        self.stats_texts.append(hp_bar2)

    def _update_state_visuals(self, player, sprite, state_ring, state_text, normal_color, low_health_color):
        """Update visual indicators based on player state"""
        # Update position of state ring and text
        state_ring.center = (player.position[0], player.position[1])
        state_text.set_position((player.position[0], player.position[1] - 40))

        # Health-based color
        health_pct = player.health / player.max_health
        if health_pct < 0.3:
            sprite.set_color(low_health_color)
        else:
            sprite.set_color(normal_color)

        # State-based visual feedback
        state = player.state.value
        if state == 'Attacking':
            state_ring.set_alpha(0.8)
            state_ring.set_edgecolor('yellow')
            state_text.set_text('ATTACKING')
            sprite.set_alpha(1.0)
        elif state == 'Dodging':
            state_ring.set_alpha(0.8)
            state_ring.set_edgecolor('cyan')
            state_text.set_text('DODGING')
            sprite.set_alpha(0.4)  # Semi-transparent during dodge
        elif state == 'Parrying':
            state_ring.set_alpha(0.8)
            state_ring.set_edgecolor('green')
            state_text.set_text('PARRYING')
            sprite.set_alpha(1.0)
        elif state == 'Stunned':
            state_ring.set_alpha(0.8)
            state_ring.set_edgecolor('purple')
            state_text.set_text('STUNNED')
            sprite.set_alpha(0.6)
        elif state == 'Recovering':
            state_ring.set_alpha(0.5)
            state_ring.set_edgecolor('gray')
            state_text.set_text('RECOVERING')
            sprite.set_alpha(0.7)
        else:  # Idle
            state_ring.set_alpha(0)
            state_text.set_text('')
            sprite.set_alpha(0.7)

    def show(self):
        """Show the visualization window"""
        plt.tight_layout()
        plt.show()
