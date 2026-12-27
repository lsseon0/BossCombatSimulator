"""
Player Controller with Dodge, Parry, and Attack mechanics
"""

from typing import Optional, Tuple
from enum import Enum
import math
from src.data.stat_loader import get_stat_db
from src.data.equipment_loader import EquippedGear, Item
from src.data.stat_utils import StatModifier


class PlayerState(Enum):
    """Player action states"""
    IDLE = "Idle"
    DODGING = "Dodging"
    PARRYING = "Parrying"
    ATTACKING = "Attacking"
    STUNNED = "Stunned"
    RECOVERING = "Recovering"


class Player:
    """Player with Soulslike combat mechanics - now data-driven from CSV"""

    def __init__(self, position: Tuple[float, float], character_id: str = "default_hunter"):
        """
        Initialize player from CSV data

        Args:
            position: Starting position (x, y)
            character_id: ID from character_stats.csv (default: "default_hunter")
        """
        # Load stats from CSV
        db = get_stat_db()
        stats = db.get_character(character_id)

        if not stats:
            raise ValueError(f"Character not found: {character_id}")

        # Basic info
        self.character_id = character_id
        self.name = stats.character_name
        self.class_type = stats.class_type
        self.position = list(position)
        self.velocity = [0.0, 0.0]

        # Stats from CSV
        self.max_health = stats.max_health
        self.health = stats.max_health
        self.max_stamina = stats.max_stamina
        self.stamina = stats.max_stamina
        self.stamina_regen = stats.stamina_regen

        # Movement from CSV
        self.move_speed = stats.move_speed
        self.dodge_speed = stats.dodge_speed

        # Combat target
        self.attack_target = None

        # State
        self.state = PlayerState.IDLE
        self.state_timer = 0

        # Dodge mechanics from CSV
        self.dodge_duration = stats.dodge_duration
        self.dodge_stamina_cost = stats.dodge_stamina_cost
        self.dodge_cooldown = stats.dodge_cooldown
        self.dodge_cooldown_timer = 0
        self.iframe_duration = stats.iframe_duration
        self.is_invincible = False

        # Parry mechanics from CSV
        self.parry_duration = stats.parry_duration
        self.parry_window = stats.parry_window
        self.parry_stamina_cost = stats.parry_stamina_cost
        self.parry_cooldown = stats.parry_cooldown
        self.parry_cooldown_timer = 0
        self.parry_success = False

        # Attack mechanics from CSV
        self.attack_damage = stats.attack_damage
        self.attack_duration = stats.attack_duration
        self.attack_stamina_cost = stats.attack_stamina_cost
        self.attack_cooldown = stats.attack_cooldown
        self.attack_cooldown_timer = 0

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

        # Stun/Recovery
        self.stun_duration = 0
        self.recovery_duration = 0

        # Input buffer (for AI simulation)
        self.input_dodge = False
        self.input_parry = False
        self.input_attack = False
        self.input_move_dir = [0, 0]

        # Combat tracking
        self.successful_dodges = 0
        self.successful_parries = 0
        self.attacks_landed = 0
        self.damage_taken = 0

        # Equipment system
        self.equipped_gear = EquippedGear()
        self.base_attack_damage = stats.attack_damage  # Store base for equipment bonuses
        self.base_defense = stats.defense

    def equip_item(self, item: Item, verbose: bool = True):
        """Equip an item (weapon or armor piece)"""
        if item.slot == "weapon":
            self.equipped_gear.weapon = item
        elif item.slot == "helmet":
            self.equipped_gear.helmet = item
        elif item.slot == "armor":
            self.equipped_gear.armor = item
        elif item.slot == "pants":
            self.equipped_gear.pants = item
        elif item.slot == "gloves":
            self.equipped_gear.gloves = item
        elif item.slot == "boots":
            self.equipped_gear.boots = item

        self._recalculate_stats()
        if verbose:
            print(f"  [EQUIP] {self.name} equipped {item.item_name}")

    def equip_armor_group(self, armor_pieces: list, verbose: bool = True):
        """
        Equip a full armor set from group

        Args:
            armor_pieces: List of armor items in the group
            verbose: Print equipment messages
        """
        for piece in armor_pieces:
            self.equip_item(piece, verbose=verbose)

        # Check for set bonuses
        group_counts = self.equipped_gear.get_armor_group_counts()
        if group_counts and verbose:
            for group_id, count in group_counts.items():
                print(f"    Set bonus: {count} pieces of {group_id}")

    def _recalculate_stats(self):
        """Recalculate stats based on equipment"""
        # Reset to base stats
        self.attack_damage = self.base_attack_damage
        self.defense = self.base_defense

        # Apply all equipped items
        self.attack_damage += self.equipped_gear.get_total_attack()
        self.defense += self.equipped_gear.get_total_defense()

        # Apply set bonuses
        from src.data.equipment_loader import get_equipment_db
        eq_db = get_equipment_db()

        group_counts = self.equipped_gear.get_armor_group_counts()
        for group_id, count in group_counts.items():
            group = eq_db.get_armor_group(group_id)
            if group:
                # Apply bonuses based on piece count
                if count >= 2:
                    self._apply_set_bonus(group.set_bonus_2)
                if count >= 4:
                    self._apply_set_bonus(group.set_bonus_4)
                if count >= 5:
                    self._apply_set_bonus(group.set_bonus_5)

    def _apply_set_bonus(self, bonus: str):
        """Apply a set bonus effect using centralized stat modifier"""
        StatModifier.apply_bonus_to_entity(self, bonus)

    def can_dodge(self) -> bool:
        """Check if player can dodge"""
        return (self.state == PlayerState.IDLE and
                self.stamina >= self.dodge_stamina_cost and
                self.dodge_cooldown_timer <= 0)

    def can_parry(self) -> bool:
        """Check if player can parry"""
        return (self.state == PlayerState.IDLE and
                self.stamina >= self.parry_stamina_cost and
                self.parry_cooldown_timer <= 0)

    def can_attack(self) -> bool:
        """Check if player can attack"""
        return (self.state == PlayerState.IDLE and
                self.stamina >= self.attack_stamina_cost and
                self.attack_cooldown_timer <= 0)

    def dodge(self, direction: Tuple[float, float] = None):
        """Execute dodge roll"""
        if not self.can_dodge():
            return False

        self.state = PlayerState.DODGING
        self.state_timer = 0
        self.stamina -= self.dodge_stamina_cost
        self.dodge_cooldown_timer = self.dodge_cooldown
        self.is_invincible = True

        # Set dodge direction
        if direction:
            length = math.sqrt(direction[0]**2 + direction[1]**2)
            if length > 0:
                self.velocity = [
                    (direction[0] / length) * self.dodge_speed,
                    (direction[1] / length) * self.dodge_speed
                ]
        else:
            # Dodge backward if no direction
            self.velocity = [0, -self.dodge_speed]

        print(f"  >>> {self.name} DODGES! (i-frames: {self.iframe_duration}s)")
        return True

    def parry(self):
        """Execute parry"""
        if not self.can_parry():
            return False

        self.state = PlayerState.PARRYING
        self.state_timer = 0
        self.stamina -= self.parry_stamina_cost
        self.parry_cooldown_timer = self.parry_cooldown
        self.parry_success = False
        self.velocity = [0, 0]

        print(f"  >>> {self.name} attempts PARRY! (window: {self.parry_window}s)")
        return True

    def attack(self, target=None):
        """Execute attack"""
        if not self.can_attack():
            return False

        self.state = PlayerState.ATTACKING
        self.state_timer = 0
        self.stamina -= self.attack_stamina_cost
        self.attack_cooldown_timer = self.attack_cooldown
        self.velocity = [0, 0]

        # Deal damage to target if provided and in range
        if target:
            import math
            dx = target.position[0] - self.position[0]
            dy = target.position[1] - self.position[1]
            distance = math.sqrt(dx**2 + dy**2)

            # Player attack range matches boss range (120)
            if distance <= 120:
                # Use new damage calculation system
                from src.combat.damage_calculator import DamageCalculator, Element

                # Player basic attack uses 1.0 multiplier and physical element
                damage = DamageCalculator.calculate_player_to_boss_damage(
                    player=self,
                    boss=target,
                    skill_multiplier=1.0,
                    skill_element=Element.PHYSICAL
                )

                target.take_damage(damage)
                print(f"  >>> {self.name} ATTACKS! ({damage:.1f} dmg) - HIT! [dist: {distance:.0f}]")
                self.attacks_landed += 1
            else:
                print(f"  >>> {self.name} ATTACKS! - MISSED (too far: {distance:.0f} > 120)")
                # Don't count miss as attack landed
        else:
            print(f"  >>> {self.name} ATTACKS!")
            self.attacks_landed += 1

        return True

    def take_damage(self, damage: float, can_parry: bool = True) -> bool:
        """
        Take damage. Returns True if damage was taken, False if avoided.
        """
        # Check invincibility frames
        if self.is_invincible:
            print(f"  >>> {self.name} DODGED the attack! (i-frames)")
            self.successful_dodges += 1
            return False

        # Check parry
        if self.state == PlayerState.PARRYING and can_parry:
            if self.state_timer <= self.parry_window:
                # Successful parry!
                print(f"  >>> {self.name} PARRIED the attack!")
                self.parry_success = True
                self.successful_parries += 1
                return False
            else:
                # Parry failed - take full damage and get stunned
                print(f"  >>> {self.name} FAILED PARRY! Stunned!")
                self.health -= damage * 1.5  # Extra damage for failed parry
                self.damage_taken += damage * 1.5
                self.enter_stun(1.5)
                return True

        # Normal damage
        self.health -= damage
        self.damage_taken += damage
        print(f"  >>> {self.name} takes {damage} damage! (HP: {self.health:.0f}/{self.max_health})")

        if self.health <= 0:
            self.health = 0
            print(f"  >>> {self.name} has been defeated!")

        return True

    def enter_stun(self, duration: float):
        """Enter stunned state"""
        self.state = PlayerState.STUNNED
        self.stun_duration = duration
        self.state_timer = 0
        self.velocity = [0, 0]

    def enter_recovery(self, duration: float):
        """Enter recovery state (after attack)"""
        self.state = PlayerState.RECOVERING
        self.recovery_duration = duration
        self.state_timer = 0
        self.velocity = [0, 0]

    def update(self, delta_time: float):
        """Update player state"""
        self.state_timer += delta_time

        # Update cooldowns
        if self.dodge_cooldown_timer > 0:
            self.dodge_cooldown_timer -= delta_time

        if self.parry_cooldown_timer > 0:
            self.parry_cooldown_timer -= delta_time

        if self.attack_cooldown_timer > 0:
            self.attack_cooldown_timer -= delta_time

        # Stamina regeneration (only when idle)
        if self.state == PlayerState.IDLE:
            self.stamina = min(self.max_stamina, self.stamina + self.stamina_regen * delta_time)

        # Update state
        if self.state == PlayerState.DODGING:
            # Check i-frame end
            if self.state_timer >= self.iframe_duration:
                self.is_invincible = False

            # Check dodge end
            if self.state_timer >= self.dodge_duration:
                self.state = PlayerState.IDLE
                self.velocity = [0, 0]

        elif self.state == PlayerState.PARRYING:
            # Check parry end
            if self.state_timer >= self.parry_duration:
                if self.parry_success:
                    # Successful parry - return to idle immediately
                    self.state = PlayerState.IDLE
                else:
                    # Failed parry - recovery period
                    self.enter_recovery(0.5)

        elif self.state == PlayerState.ATTACKING:
            # Check attack end
            if self.state_timer >= self.attack_duration:
                self.enter_recovery(0.3)

        elif self.state == PlayerState.STUNNED:
            if self.state_timer >= self.stun_duration:
                self.state = PlayerState.IDLE
                print(f"  >>> {self.name} recovered from stun!")

        elif self.state == PlayerState.RECOVERING:
            if self.state_timer >= self.recovery_duration:
                self.state = PlayerState.IDLE

        # Update position
        self.position[0] += self.velocity[0] * delta_time
        self.position[1] += self.velocity[1] * delta_time

        # Process inputs (for AI/automated control)
        self._process_inputs()

    def _process_inputs(self):
        """Process buffered inputs"""
        if self.input_dodge and self.can_dodge():
            direction = self.input_move_dir if any(self.input_move_dir) else None
            self.dodge(direction)
            self.input_dodge = False

        elif self.input_parry and self.can_parry():
            self.parry()
            self.input_parry = False

        elif self.input_attack and self.can_attack():
            # Pass target if we have one stored
            target = getattr(self, 'attack_target', None)
            self.attack(target)
            self.input_attack = False

        # Movement (only when idle)
        if self.state == PlayerState.IDLE and any(self.input_move_dir):
            length = math.sqrt(self.input_move_dir[0]**2 + self.input_move_dir[1]**2)
            if length > 0:
                self.velocity = [
                    (self.input_move_dir[0] / length) * self.move_speed,
                    (self.input_move_dir[1] / length) * self.move_speed
                ]
            else:
                self.velocity = [0, 0]
        elif self.state == PlayerState.IDLE:
            self.velocity = [0, 0]

    def get_combat_stats(self) -> str:
        """Get combat statistics"""
        return (f"Dodges: {self.successful_dodges} | "
                f"Parries: {self.successful_parries} | "
                f"Attacks: {self.attacks_landed} | "
                f"Damage Taken: {self.damage_taken:.0f}")

    def __str__(self) -> str:
        hp_pct = (self.health / self.max_health) * 100
        stamina_pct = (self.stamina / self.max_stamina) * 100
        return (f"{self.name} [{self.state.value}] "
                f"HP: {hp_pct:.0f}% | Stamina: {stamina_pct:.0f}%")
