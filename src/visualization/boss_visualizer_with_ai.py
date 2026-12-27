"""
Enhanced Boss Fight Visualizer with AI Decision Tree Visualization
Combines boss combat visualization with Player AI decision-making and Boss BT visualization
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.gridspec import GridSpec
from src.utils.ai_decision_visualizer import AIDecisionVisualizer, BehaviorTreeVisualizer


class Camera:
    """Smooth camera that follows combat action"""

    def __init__(self, view_width=400, view_height=400, smoothness=0.1):
        self.view_width = view_width
        self.view_height = view_height
        self.smoothness = smoothness
        self.x = 0.0
        self.y = 0.0
        self.target_x = 0.0
        self.target_y = 0.0

    def set_target(self, target_x, target_y):
        self.target_x = target_x
        self.target_y = target_y

    def update(self, delta_time=1.0):
        lerp_factor = self.smoothness
        self.x += (self.target_x - self.x) * lerp_factor
        self.y += (self.target_y - self.y) * lerp_factor

    def get_bounds(self):
        half_width = self.view_width / 2
        half_height = self.view_height / 2
        x_min = self.x - half_width
        x_max = self.x + half_width
        y_min = self.y - half_height
        y_max = self.y + half_height
        return x_min, x_max, y_min, y_max


class EnhancedBossVisualizer:
    """
    Enhanced boss fight visualizer with AI visualization
    Layout: Combat arena (top) + Player AI (bottom left) + Boss BT (bottom right)
    """

    def __init__(self, boss, player, player_ai, boss_bt_root=None,
                 player_name="Player", boss_name="Boss", camera_smoothness=0.15):
        """
        Initialize enhanced boss fight visualizer

        Args:
            boss: Boss entity
            player: Player entity
            player_ai: Player AI controller
            boss_bt_root: Boss behavior tree root node (optional)
            player_name: Player display name
            boss_name: Boss display name
            camera_smoothness: Camera smoothness
        """
        self.boss = boss
        self.player = player
        self.player_ai = player_ai
        self.boss_bt_root = boss_bt_root
        self.player_name = player_name
        self.boss_name = boss_name

        # Initialize camera
        self.camera = Camera(view_width=400, view_height=400, smoothness=camera_smoothness)
        mid_x = (boss.position[0] + player.position[0]) / 2
        mid_y = (boss.position[1] + player.position[1]) / 2
        self.camera.x = mid_x
        self.camera.y = mid_y
        self.camera.target_x = mid_x
        self.camera.target_y = mid_y

        # Create figure with GridSpec layout
        self.fig = plt.figure(figsize=(18, 12))
        gs = GridSpec(3, 2, figure=self.fig, height_ratios=[2, 0.8, 1], hspace=0.3, wspace=0.3)

        # Title
        self.fig.suptitle(f'Boss Fight: {player_name} vs {boss_name}',
                         fontsize=16, fontweight='bold')

        # Combat arena (top, spans both columns)
        self.ax_combat = self.fig.add_subplot(gs[0, :])

        # Stats panel (middle, spans both columns)
        self.ax_stats = self.fig.add_subplot(gs[1, :])

        # AI visualization panels (bottom)
        self.ax_player_ai = self.fig.add_subplot(gs[2, 0])
        self.ax_boss_bt = self.fig.add_subplot(gs[2, 1])

        # Setup combat arena
        self.ax_combat.set_aspect('equal')
        self.ax_combat.set_title('Combat Arena', fontweight='bold', fontsize=12)
        self.ax_combat.grid(True, alpha=0.3)

        # Boss sprite (larger)
        self.boss_sprite = patches.Circle((0, 0), 50, color='red', alpha=0.7)
        self.ax_combat.add_patch(self.boss_sprite)

        # Player sprite
        self.player_sprite = patches.Circle((0, 0), 30, color='blue', alpha=0.7)
        self.ax_combat.add_patch(self.player_sprite)

        # State indicators
        self.boss_state_ring = patches.Circle((0, 0), 60, fill=False, edgecolor='orange',
                                              linewidth=3, alpha=0)
        self.player_state_ring = patches.Circle((0, 0), 40, fill=False, edgecolor='cyan',
                                               linewidth=3, alpha=0)
        self.ax_combat.add_patch(self.boss_state_ring)
        self.ax_combat.add_patch(self.player_state_ring)

        # Telegraph indicator for boss
        self.telegraph_ring = patches.Circle((0, 0), 120, fill=False, edgecolor='red',
                                            linewidth=4, alpha=0, linestyle='--')
        self.ax_combat.add_patch(self.telegraph_ring)

        # Name labels
        self.boss_label = self.ax_combat.text(0, 0, boss_name, ha='center', va='bottom',
                                              fontsize=12, fontweight='bold', color='red')
        self.player_label = self.ax_combat.text(0, 0, player_name, ha='center', va='bottom',
                                               fontsize=10, fontweight='bold', color='blue')

        # State text labels
        self.boss_state_text = self.ax_combat.text(0, 0, '', ha='center', va='top',
                                                   fontsize=10, color='orange', fontweight='bold')
        self.player_state_text = self.ax_combat.text(0, 0, '', ha='center', va='top',
                                                     fontsize=9, color='cyan')

        # Setup stats panel
        self.ax_stats.set_xlim(0, 1)
        self.ax_stats.set_ylim(0, 1)
        self.ax_stats.axis('off')
        self.stats_texts = []

        # Initialize AI visualizers
        self.player_ai_viz = AIDecisionVisualizer(self.ax_player_ai, player_ai,
                                                   player_name, 'left')

        # Initialize Boss BT visualizer if BT root is provided
        self.boss_bt_viz = None
        self.boss_fsm_viz_enabled = False
        if boss_bt_root is not None:
            self.boss_bt_viz = BehaviorTreeVisualizer(self.ax_boss_bt, boss_bt_root, boss_name)
        else:
            # Show Boss FSM state info instead
            self.boss_fsm_viz_enabled = True
            self.ax_boss_bt.clear()
            self.ax_boss_bt.set_xlim(0, 10)
            self.ax_boss_bt.set_ylim(0, 10)
            self.ax_boss_bt.axis('off')

            # Title
            self.ax_boss_bt.text(5, 9.5, f"{boss_name} FSM State",
                                ha='center', va='center', fontsize=14, fontweight='bold', color='white')

            # Subtitle
            self.ax_boss_bt.text(5, 8.8, "(Finite State Machine)",
                                ha='center', va='center', fontsize=9, color='gray', style='italic')

            # State display objects (will be updated)
            self.boss_state_texts = []

    def update(self, current_time=0.0):
        """Update all visualization components"""
        # Update camera to follow midpoint
        mid_x = (self.boss.position[0] + self.player.position[0]) / 2
        mid_y = (self.boss.position[1] + self.player.position[1]) / 2
        self.camera.set_target(mid_x, mid_y)
        self.camera.update()

        # Update camera bounds
        x_min, x_max, y_min, y_max = self.camera.get_bounds()
        self.ax_combat.set_xlim(x_min, x_max)
        self.ax_combat.set_ylim(y_min, y_max)

        # Update entity positions
        self.boss_sprite.center = (self.boss.position[0], self.boss.position[1])
        self.player_sprite.center = (self.player.position[0], self.player.position[1])

        # Update labels
        self.boss_label.set_position((self.boss.position[0], self.boss.position[1] + 60))
        self.player_label.set_position((self.player.position[0], self.player.position[1] + 40))

        # Update state visuals
        self._update_boss_visuals()
        self._update_player_visuals()

        # Update stats panel
        self._update_stats_panel()

        # Update AI visualizers
        self.player_ai_viz.update(current_time)
        if self.boss_bt_viz is not None:
            self.boss_bt_viz.update(current_time)
        elif self.boss_fsm_viz_enabled:
            self._update_boss_fsm_visualization()

    def _update_boss_visuals(self):
        """Update boss visual indicators"""
        # Update ring position
        self.boss_state_ring.center = (self.boss.position[0], self.boss.position[1])
        self.boss_state_text.set_position((self.boss.position[0], self.boss.position[1] - 60))
        self.telegraph_ring.center = (self.boss.position[0], self.boss.position[1])

        # Health-based color
        health_pct = self.boss.health / self.boss.max_health
        if health_pct < 0.3:
            self.boss_sprite.set_color('darkred')
        else:
            self.boss_sprite.set_color('red')

        # Telegraph indicator
        if hasattr(self.boss, 'current_telegraph') and self.boss.current_telegraph:
            self.telegraph_ring.set_alpha(0.8)
            telegraph_colors = {
                'LOW': 'yellow',
                'MEDIUM': 'orange',
                'HIGH': 'red',
                'LETHAL': 'purple'
            }
            self.telegraph_ring.set_edgecolor(
                telegraph_colors.get(self.boss.current_telegraph, 'red')
            )
        else:
            self.telegraph_ring.set_alpha(0)

        # State-based visuals
        if hasattr(self.boss, 'state'):
            state = self.boss.state.value
            if state == 'Attacking':
                self.boss_state_ring.set_alpha(0.8)
                self.boss_state_ring.set_edgecolor('yellow')
                self.boss_state_text.set_text('ATTACKING')
            elif state == 'Telegraphing':
                self.boss_state_ring.set_alpha(0.8)
                self.boss_state_ring.set_edgecolor('orange')
                self.boss_state_text.set_text('TELEGRAPHING')
            elif state == 'Recovering':
                self.boss_state_ring.set_alpha(0.6)
                self.boss_state_ring.set_edgecolor('gray')
                self.boss_state_text.set_text('RECOVERING')
            else:
                self.boss_state_ring.set_alpha(0)
                self.boss_state_text.set_text('')

    def _update_player_visuals(self):
        """Update player visual indicators"""
        self.player_state_ring.center = (self.player.position[0], self.player.position[1])
        self.player_state_text.set_position((self.player.position[0], self.player.position[1] - 40))

        # Health-based color
        health_pct = self.player.health / self.player.max_health
        if health_pct < 0.3:
            self.player_sprite.set_color('darkblue')
        else:
            self.player_sprite.set_color('blue')

        # State-based visuals
        state = self.player.state.value
        if state == 'Attacking':
            self.player_state_ring.set_alpha(0.8)
            self.player_state_ring.set_edgecolor('yellow')
            self.player_state_text.set_text('ATTACKING')
            self.player_sprite.set_alpha(1.0)
        elif state == 'Dodging':
            self.player_state_ring.set_alpha(0.8)
            self.player_state_ring.set_edgecolor('cyan')
            self.player_state_text.set_text('DODGING')
            self.player_sprite.set_alpha(0.4)
        elif state == 'Parrying':
            self.player_state_ring.set_alpha(0.8)
            self.player_state_ring.set_edgecolor('green')
            self.player_state_text.set_text('PARRYING')
            self.player_sprite.set_alpha(1.0)
        elif state == 'Stunned':
            self.player_state_ring.set_alpha(0.8)
            self.player_state_ring.set_edgecolor('purple')
            self.player_state_text.set_text('STUNNED')
            self.player_sprite.set_alpha(0.6)
        elif state == 'Recovering':
            self.player_state_ring.set_alpha(0.5)
            self.player_state_ring.set_edgecolor('gray')
            self.player_state_text.set_text('RECOVERING')
            self.player_sprite.set_alpha(0.7)
        else:
            self.player_state_ring.set_alpha(0)
            self.player_state_text.set_text('')
            self.player_sprite.set_alpha(0.7)

    def _update_stats_panel(self):
        """Update stats panel"""
        # Clear previous stats
        for text in self.stats_texts:
            text.remove()
        self.stats_texts.clear()

        player_health_pct = self.player.health / self.player.max_health
        boss_health_pct = self.boss.health / self.boss.max_health

        # Player stats (left)
        y_pos = 0.8
        self.stats_texts.append(
            self.ax_stats.text(0.02, y_pos, f"{self.player_name}", fontsize=12,
                              fontweight='bold', color='blue')
        )
        y_pos -= 0.18
        self.stats_texts.append(
            self.ax_stats.text(0.02, y_pos,
                              f"HP: {self.player.health:.0f}/{self.player.max_health:.0f} ({player_health_pct*100:.0f}%)",
                              fontsize=10)
        )
        y_pos -= 0.15
        self.stats_texts.append(
            self.ax_stats.text(0.02, y_pos,
                              f"Stamina: {self.player.stamina:.0f}/{self.player.max_stamina:.0f}",
                              fontsize=9)
        )
        y_pos -= 0.15
        self.stats_texts.append(
            self.ax_stats.text(0.02, y_pos,
                              f"Attacks: {self.player.attacks_landed} | Dodges: {self.player.successful_dodges}",
                              fontsize=8)
        )

        # Boss stats (right)
        y_pos = 0.8
        self.stats_texts.append(
            self.ax_stats.text(0.52, y_pos, f"{self.boss_name}", fontsize=12,
                              fontweight='bold', color='red')
        )
        y_pos -= 0.18
        self.stats_texts.append(
            self.ax_stats.text(0.52, y_pos,
                              f"HP: {self.boss.health:.0f}/{self.boss.max_health:.0f} ({boss_health_pct*100:.0f}%)",
                              fontsize=10)
        )

        # HP bars
        bar_width = 0.45
        bar_height = 0.05

        # Player HP bar
        hp_bar_player_bg = patches.Rectangle((0.02, 0.05), bar_width, bar_height,
                                             facecolor='gray', alpha=0.3)
        hp_bar_player = patches.Rectangle((0.02, 0.05), bar_width * player_health_pct, bar_height,
                                          facecolor='blue', alpha=0.7)
        self.ax_stats.add_patch(hp_bar_player_bg)
        self.ax_stats.add_patch(hp_bar_player)
        self.stats_texts.append(hp_bar_player_bg)
        self.stats_texts.append(hp_bar_player)

        # Boss HP bar
        hp_bar_boss_bg = patches.Rectangle((0.52, 0.05), bar_width, bar_height,
                                           facecolor='gray', alpha=0.3)
        hp_bar_boss = patches.Rectangle((0.52, 0.05), bar_width * boss_health_pct, bar_height,
                                        facecolor='red', alpha=0.7)
        self.ax_stats.add_patch(hp_bar_boss_bg)
        self.ax_stats.add_patch(hp_bar_boss)
        self.stats_texts.append(hp_bar_boss_bg)
        self.stats_texts.append(hp_bar_boss)

    def _update_boss_fsm_visualization(self):
        """Update Boss FSM state visualization"""
        # Clear previous state texts
        for text in self.boss_state_texts:
            text.remove()
        self.boss_state_texts.clear()

        # Get boss state
        if hasattr(self.boss, 'state'):
            current_state = self.boss.state.value
            current_phase = getattr(self.boss, 'phase', 1)

            # Define FSM states and positions
            states = [
                ('Idle', 5, 7.5),
                ('Approach', 5, 6.5),
                ('Telegraphing', 5, 5.5),
                ('Attacking', 5, 4.5),
                ('Recovering', 5, 3.5),
            ]

            # Draw state nodes
            for state_name, x, y in states:
                is_current = (state_name == current_state)

                # Node color
                if is_current:
                    color = '#FFD700'  # Gold for current
                    alpha = 1.0
                    edge_color = 'white'
                    edge_width = 4
                else:
                    color = '#555555'  # Dark gray for inactive
                    alpha = 0.5
                    edge_color = 'black'
                    edge_width = 2

                # Draw box
                from matplotlib.patches import FancyBboxPatch
                box = FancyBboxPatch(
                    (x - 1.5, y - 0.35), 3.0, 0.7,
                    boxstyle="round,pad=0.08",
                    edgecolor=edge_color,
                    facecolor=color,
                    alpha=alpha,
                    linewidth=edge_width,
                    zorder=2
                )
                self.ax_boss_bt.add_patch(box)
                self.boss_state_texts.append(box)

                # Label
                text = self.ax_boss_bt.text(
                    x, y, state_name,
                    fontsize=11 if is_current else 9,
                    fontweight='bold' if is_current else 'normal',
                    ha='center', va='center',
                    color='black',
                    zorder=3
                )
                self.boss_state_texts.append(text)

                # Arrow to next state
                if state_name != 'Recovering':
                    from matplotlib.patches import FancyArrowPatch
                    arrow = FancyArrowPatch(
                        (x, y - 0.4), (x, y - 0.6),
                        arrowstyle='->,head_width=0.3,head_length=0.2',
                        color='white' if is_current else 'gray',
                        linewidth=2 if is_current else 1,
                        alpha=0.7,
                        zorder=1
                    )
                    self.ax_boss_bt.add_patch(arrow)
                    self.boss_state_texts.append(arrow)

            # Info panel
            y_pos = 2.2
            info_text = self.ax_boss_bt.text(
                5, y_pos,
                f"Current State: {current_state}",
                fontsize=11, fontweight='bold',
                ha='center', va='center',
                color='#FFD700'
            )
            self.boss_state_texts.append(info_text)

            y_pos -= 0.5
            phase_text = self.ax_boss_bt.text(
                5, y_pos,
                f"Phase: {current_phase}",
                fontsize=10,
                ha='center', va='center',
                color='cyan'
            )
            self.boss_state_texts.append(phase_text)

            # Additional info
            if hasattr(self.boss, 'current_telegraph') and self.boss.current_telegraph:
                y_pos -= 0.5
                telegraph_text = self.ax_boss_bt.text(
                    5, y_pos,
                    f"Telegraph: {self.boss.current_telegraph}",
                    fontsize=9,
                    ha='center', va='center',
                    color='orange'
                )
                self.boss_state_texts.append(telegraph_text)

    def show(self):
        """Show the visualization window"""
        plt.tight_layout()
        plt.show()
