"""
Soulslike Boss with reactive combat mechanics
"""

from src.entities.hybrid_monster import HybridMonster
from typing import Tuple, Optional
from src.data.stat_loader import get_stat_db


class SoulslikeBoss(HybridMonster):
    """
    Boss designed for Soulslike combat - now data-driven from CSV:
    - Telegraphed attacks
    - Punishable recovery windows
    - Reactive to player actions
    - Stats loaded from monster_stats.csv
    """

    def __init__(
        self,
        position: Tuple[float, float],
        behavior_tree,
        monster_id: str = "cursed_knight"
    ):
        """
        Initialize boss from CSV data

        Args:
            position: Starting position (x, y)
            behavior_tree: Behavior tree for AI
            monster_id: ID from monster_stats.csv (default: "cursed_knight")
        """
        # Load stats from CSV
        db = get_stat_db()
        stats = db.get_monster(monster_id)

        if not stats:
            raise ValueError(f"Monster not found: {monster_id}")

        # Store stat data
        self.monster_id = monster_id
        self.monster_type = stats.monster_type
        self.phase2_hp_threshold = stats.phase2_hp_threshold
        self.phase2_speed_mult = stats.phase2_speed_mult
        self.phase2_damage_mult = stats.phase2_damage_mult
        self.phase3_hp_threshold = stats.phase3_hp_threshold
        self.phase3_speed_mult = stats.phase3_speed_mult
        self.phase3_damage_mult = stats.phase3_damage_mult
        self.phase3_telegraph_mult = stats.phase3_telegraph_mult

        # Store base stats for phase multipliers
        self.base_move_speed = stats.move_speed
        self.base_attack_damage = stats.attack_damage

        # Defense from CSV
        self.defense = stats.defense

        # Element attacks dict
        self.element_attacks = {
            'fire': stats.fire_attack,
            'ice': stats.ice_attack,
            'lightning': stats.lightning_attack,
            'dark': stats.dark_attack,
            'physical': stats.physical_attack
        }

        # Element resistances dict
        self.element_resistances = {
            'fire': stats.fire_resistance,
            'ice': stats.ice_resistance,
            'lightning': stats.lightning_resistance,
            'dark': stats.dark_resistance,
            'physical': stats.physical_resistance
        }

        # Initialize parent with CSV stats
        super().__init__(
            name=stats.monster_name,
            position=position,
            behavior_tree=behavior_tree,
            health=stats.max_health,
            attack_damage=stats.attack_damage,
            move_speed=stats.move_speed,
            detection_range=stats.detection_range,
            attack_range=stats.attack_range
        )

        # Soulslike specific
        self.current_telegraph = None  # "LOW", "MEDIUM", "HIGH", "LETHAL"
        self.current_attack_parryable = True  # Can the telegraphed attack be parried?
        self.next_hit_at = None  # Game time (elapsed_time) when the telegraphed attack lands
        self.telegraph_mult = 1.0  # Scales telegraph durations (shortened in phase 3)
        self.is_vulnerable = False  # True during recovery windows
        self.can_be_interrupted = False

        # Phase system
        self.current_phase = 1
        self.phase_transition_triggered = False

    def update(self, delta_time: float):
        """Update with phase checking using CSV thresholds"""
        # Check phase transitions
        hp_percent = self.get_health_percent()

        if hp_percent <= self.phase2_hp_threshold and self.current_phase == 1:
            self.enter_phase_2()
        elif hp_percent <= self.phase3_hp_threshold and self.current_phase == 2:
            self.enter_phase_3()

        # Normal update
        super().update(delta_time)

    def enter_phase_2(self):
        """Enter phase 2 using CSV multipliers"""
        self.current_phase = 2
        self.move_speed = self.base_move_speed * self.phase2_speed_mult
        self.attack_damage = self.base_attack_damage * self.phase2_damage_mult
        print(f"\n{'='*60}")
        print(f"  [PHASE 2] {self.name} ENTERS PHASE 2!")
        print(f"  Speed x{self.phase2_speed_mult}, Damage x{self.phase2_damage_mult}")
        print(f"{'='*60}\n")

    def enter_phase_3(self):
        """Enter phase 3 using CSV multipliers"""
        self.current_phase = 3
        self.move_speed = self.base_move_speed * self.phase3_speed_mult
        self.attack_damage = self.base_attack_damage * self.phase3_damage_mult
        self.telegraph_mult = self.phase3_telegraph_mult
        print(f"\n{'='*60}")
        print(f"  [PHASE 3] {self.name} ENRAGED - PHASE 3!")
        print(f"  Speed x{self.phase3_speed_mult}, Damage x{self.phase3_damage_mult}, "
              f"Telegraph x{self.phase3_telegraph_mult}")
        print(f"{'='*60}\n")

    def take_damage(self, damage: float):
        """Take damage with vulnerability bonus"""
        if self.is_vulnerable:
            # Extra damage during openings
            actual_damage = damage * 1.5
            print(f"  [PUNISH!] {self.name} takes {actual_damage:.0f} damage (1.5x during opening)!")
        else:
            actual_damage = damage
            print(f"  -> {self.name} takes {actual_damage:.0f} damage")

        self.health -= actual_damage

        if self.health <= 0:
            self.health = 0
            print(f"\n{'='*60}")
            print(f"  [DEFEATED] {self.name} HAS BEEN DEFEATED!")
            print(f"{'='*60}\n")

    def get_telegraph_color(self) -> str:
        """Get color for current telegraph danger level"""
        colors = {
            "LOW": "#4CAF50",
            "MEDIUM": "#FF9800",
            "HIGH": "#F44336",
            "LETHAL": "#9C27B0"
        }
        return colors.get(self.current_telegraph, "#888888")

    def __str__(self) -> str:
        phase_str = f"[Phase {self.current_phase}]"
        vulnerable_str = " [VULNERABLE]" if self.is_vulnerable else ""
        telegraph_str = f" [Telegraph: {self.current_telegraph}]" if self.current_telegraph else ""

        fsm_str = f" | FSM: {self.current_fsm_state}" if self.current_fsm_state else ""

        return (f"{self.name} {phase_str}{vulnerable_str}{telegraph_str} "
                f"HP: {self.health:.0f}/{self.max_health:.0f} - "
                f"BT: {self.current_bt_behavior}{fsm_str}")
