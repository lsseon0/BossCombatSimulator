"""
PvP AI controller - simulates intelligent player vs player combat
Different from boss AI - focuses on player-like decision making
"""

import random
import math


class PvPAI:
    """
    AI that controls a player character in PvP combat
    Uses different strategies than boss AI:
    - More reactive and opportunistic
    - Uses spacing and footsies
    - Punishes mistakes
    - Manages stamina carefully
    """

    def __init__(self, controlled_player, opponent, skill_level: float = 0.85, playstyle: str = "balanced"):
        """
        Initialize PvP AI

        Args:
            controlled_player: The player entity this AI controls
            opponent: The enemy player entity
            skill_level: 0-1, affects reaction time and decision quality
            playstyle: "aggressive", "defensive", "balanced", or "technical"
        """
        self.player = controlled_player
        self.opponent = opponent
        self.skill_level = skill_level
        self.playstyle = playstyle

        # Timing and reaction
        self.reaction_time = 0.2 * (1.0 - skill_level * 0.5)  # 0.1-0.2s based on skill
        self.attack_cooldown = 0.8  # Minimum time between attacks
        self.last_attack_time = 0
        self.last_dodge_time = 0
        self.last_parry_time = 0

        # State tracking
        self.is_reacting = False
        self.reaction_timer = 0
        self.chosen_reaction = None

        # Playstyle parameters
        self._setup_playstyle()

        # Learning/adaptation
        self.opponent_attack_count = 0
        self.opponent_last_attack_time = 0
        self.attack_pattern_detected = False

        # Decision tracking for visualization
        self.decision_nodes = {}  # Current state of all decision nodes
        self.active_decision_path = []  # Current active decision path
        self.last_decision = None  # Last decision made
        self.decision_details = {}  # Details for each decision node

    def _setup_playstyle(self):
        """Configure AI behavior based on playstyle"""
        if self.playstyle == "aggressive":
            self.aggression = 0.85
            self.preferred_distance = 90  # Close range
            self.stamina_reserve = 20  # Lower reserve for more attacks
            self.parry_preference = 0.3  # Prefer dodging to stay mobile

        elif self.playstyle == "defensive":
            self.aggression = 0.40
            self.preferred_distance = 130  # Medium-long range
            self.stamina_reserve = 50  # High reserve for safety
            self.parry_preference = 0.7  # Prefer parrying to conserve stamina

        elif self.playstyle == "technical":
            self.aggression = 0.65
            self.preferred_distance = 110  # Optimal spacing
            self.stamina_reserve = 35  # Balanced reserve
            self.parry_preference = 0.8  # High parry preference for counters

        else:  # balanced
            self.aggression = 0.60
            self.preferred_distance = 105  # Medium range
            self.stamina_reserve = 30
            self.parry_preference = 0.5  # Balanced defense

    def update(self, delta_time: float, current_time: float):
        """Update AI decision making"""
        # Reset inputs
        self.player.input_dodge = False
        self.player.input_parry = False
        self.player.input_attack = False
        self.player.input_move_dir = [0, 0]

        # Reset decision tracking for this frame
        self.decision_nodes = {}
        self.active_decision_path = []
        self.decision_details = {}

        # Can't act if in action state
        if self.player.state.value in ['Stunned', 'Recovering', 'Dodging', 'Parrying', 'Attacking']:
            self.decision_nodes['state_check'] = 'blocked'
            self.decision_details['state_check'] = {'reason': f"In {self.player.state.value} state"}
            return

        self.decision_nodes['state_check'] = 'passed'

        # Update reaction timer
        if self.is_reacting:
            self.reaction_timer -= delta_time
            self.decision_nodes['reaction_timer'] = 'active'
            self.decision_details['reaction_timer'] = {
                'remaining': f"{self.reaction_timer:.2f}s",
                'type': self.chosen_reaction
            }
            self.active_decision_path = ['reaction_timer']

            if self.reaction_timer <= 0:
                self._execute_reaction()
                self.is_reacting = False
            else:
                return  # Still in reaction window

        # Track opponent attacks for pattern recognition
        self._track_opponent_behavior(current_time)

        # Priority 1: React to opponent's attack
        is_attacking = self._is_opponent_attacking()
        self.decision_nodes['check_opponent_attack'] = 'active' if is_attacking else 'inactive'
        self.decision_details['check_opponent_attack'] = {
            'opponent_state': self.opponent.state.value,
            'result': is_attacking
        }

        if is_attacking:
            self.active_decision_path = ['check_opponent_attack', 'react_to_attack']
            self.last_decision = 'react_to_attack'
            self._react_to_attack(current_time)
            return

        # Priority 2: Punish opponent vulnerability
        is_vulnerable = self._is_opponent_vulnerable()
        self.decision_nodes['check_opponent_vulnerable'] = 'active' if is_vulnerable else 'inactive'
        self.decision_details['check_opponent_vulnerable'] = {
            'opponent_state': self.opponent.state.value,
            'result': is_vulnerable
        }

        if is_vulnerable:
            self.active_decision_path = ['check_opponent_vulnerable', 'punish_opponent']
            self.last_decision = 'punish_opponent'
            self._punish_opponent(current_time)
            return

        # Priority 3: Create opening / pressure opponent
        should_attack = self._should_attack(current_time)
        distance = self._get_distance_to_opponent()
        self.decision_nodes['check_should_attack'] = 'active' if should_attack else 'inactive'
        self.decision_details['check_should_attack'] = {
            'distance': f"{distance:.0f}",
            'stamina': f"{self.player.stamina:.0f}",
            'cooldown': f"{current_time - self.last_attack_time:.1f}s",
            'result': should_attack
        }

        if should_attack:
            self.active_decision_path = ['check_should_attack', 'initiate_attack']
            self.last_decision = 'initiate_attack'
            self._initiate_attack(current_time)
            return

        # Priority 4: Maintain spacing and position
        self.active_decision_path = ['manage_spacing']
        self.last_decision = 'manage_spacing'
        self.decision_nodes['manage_spacing'] = 'active'
        self.decision_details['manage_spacing'] = {
            'distance': f"{distance:.0f}",
            'preferred': f"{self.preferred_distance:.0f}",
            'stamina': f"{self.player.stamina:.0f}"
        }
        self._manage_spacing()

    def _is_opponent_attacking(self) -> bool:
        """Check if opponent is currently attacking"""
        return self.opponent.state.value == 'Attacking'

    def _is_opponent_vulnerable(self) -> bool:
        """Check if opponent is vulnerable to attack"""
        return self.opponent.state.value in ['Recovering', 'Stunned']

    def _track_opponent_behavior(self, current_time: float):
        """Track opponent's attack patterns"""
        if self._is_opponent_attacking():
            if current_time - self.opponent_last_attack_time > 1.0:
                self.opponent_attack_count += 1
                self.opponent_last_attack_time = current_time

                # Detect if opponent is spamming attacks
                if self.opponent_attack_count >= 3:
                    self.attack_pattern_detected = True

    def _react_to_attack(self, current_time: float):
        """React to opponent's incoming attack"""
        # Skill check - might fail to react
        if random.random() > self.skill_level:
            print(f"  [PvP AI - {self.player.name}] Failed to react!")
            return

        # Already reacting
        if self.is_reacting:
            return

        distance = self._get_distance_to_opponent()

        # Out of range - safe
        if distance > 150:
            return

        # Decide defense based on playstyle and stamina
        has_stamina_dodge = self.player.stamina >= self.player.dodge_stamina_cost
        has_stamina_parry = self.player.stamina >= self.player.parry_stamina_cost

        # Technical playstyle prefers parry for counters
        prefer_parry = random.random() < self.parry_preference

        if prefer_parry and has_stamina_parry and self.player.can_parry():
            self.chosen_reaction = 'parry'
            self.reaction_timer = self.reaction_time
            self.is_reacting = True
            print(f"  [PvP AI - {self.player.name}] Preparing parry! (distance: {distance:.0f})")

        elif has_stamina_dodge and self.player.can_dodge():
            self.chosen_reaction = 'dodge'
            self.reaction_timer = self.reaction_time
            self.is_reacting = True
            print(f"  [PvP AI - {self.player.name}] Preparing dodge! (distance: {distance:.0f})")

        elif has_stamina_parry and self.player.can_parry():
            # Fallback to parry if can't dodge
            self.chosen_reaction = 'parry'
            self.reaction_timer = self.reaction_time
            self.is_reacting = True

    def _execute_reaction(self):
        """Execute the chosen defensive reaction"""
        if self.chosen_reaction == 'dodge':
            # Dodge away from or past opponent (spacing dependent)
            distance = self._get_distance_to_opponent()

            if distance < 100:
                # Too close - dodge away
                dx = self.player.position[0] - self.opponent.position[0]
                dy = self.player.position[1] - self.opponent.position[1]
            else:
                # Medium range - dodge to side
                dx = self.opponent.position[0] - self.player.position[0]
                dy = self.opponent.position[1] - self.player.position[1]
                # Perpendicular dodge
                dx, dy = -dy, dx

            dist = math.sqrt(dx**2 + dy**2)
            if dist > 0:
                dodge_dir = (dx/dist, dy/dist)
            else:
                dodge_dir = (0, -1)

            self.player.input_dodge = True
            self.player.input_move_dir = list(dodge_dir)

        elif self.chosen_reaction == 'parry':
            self.player.input_parry = True

        self.chosen_reaction = None

    def _punish_opponent(self, current_time: float):
        """Punish vulnerable opponent"""
        # Cooldown check
        if current_time - self.last_attack_time < self.attack_cooldown * 0.5:
            return

        # Stamina check
        if self.player.stamina < self.stamina_reserve + self.player.attack_stamina_cost:
            return

        distance = self._get_distance_to_opponent()

        # Move closer if needed
        if distance > 110:
            self._move_towards_opponent()
            return

        # PUNISH!
        if self.player.can_attack():
            self.player.attack_target = self.opponent
            self.player.input_attack = True
            self.last_attack_time = current_time
            print(f"  [PvP AI - {self.player.name}] PUNISH! Attacking vulnerable opponent! (stamina: {self.player.stamina:.0f})")

    def _should_attack(self, current_time: float) -> bool:
        """Decide whether to initiate an attack"""
        # Cooldown check
        if current_time - self.last_attack_time < self.attack_cooldown:
            return False

        # Stamina check
        if self.player.stamina < self.stamina_reserve + self.player.attack_stamina_cost:
            return False

        # Distance check
        distance = self._get_distance_to_opponent()
        if distance > 120:
            return False

        # Opponent stamina check (exploit low stamina)
        opponent_low_stamina = self.opponent.stamina < 30

        # Aggression check with modifiers
        aggression_roll = self.aggression

        # More aggressive if opponent is low stamina
        if opponent_low_stamina:
            aggression_roll += 0.2

        # More aggressive if we have health advantage
        health_ratio = self.player.health / self.opponent.health if self.opponent.health > 0 else 2.0
        if health_ratio > 1.3:
            aggression_roll += 0.15
        elif health_ratio < 0.7:
            aggression_roll -= 0.15

        return random.random() < aggression_roll

    def _initiate_attack(self, current_time: float):
        """Initiate an attack on opponent"""
        distance = self._get_distance_to_opponent()

        # Move closer if needed
        if distance > 110:
            self._move_towards_opponent()
            return

        # Attack!
        if self.player.can_attack():
            self.player.attack_target = self.opponent
            self.player.input_attack = True
            self.last_attack_time = current_time
            print(f"  [PvP AI - {self.player.name}] Initiating attack! (distance: {distance:.0f}, stamina: {self.player.stamina:.0f})")

    def _manage_spacing(self):
        """Maintain optimal spacing from opponent"""
        distance = self._get_distance_to_opponent()

        # Adjust preferred distance based on stamina
        current_preferred = self.preferred_distance
        if self.player.stamina < 40:
            current_preferred += 30  # Stay farther when low stamina
        elif self.player.stamina > 80:
            current_preferred -= 10  # More aggressive when high stamina

        # Move to maintain spacing
        if distance > current_preferred + 20:
            # Too far - move in
            self._move_towards_opponent()

        elif distance < current_preferred - 20:
            # Too close - back up
            dx = self.player.position[0] - self.opponent.position[0]
            dy = self.player.position[1] - self.opponent.position[1]
            dist = math.sqrt(dx**2 + dy**2)
            if dist > 0:
                self.player.input_move_dir = [dx/dist, dy/dist]

        else:
            # Good spacing - strafe/circle
            dx = self.opponent.position[0] - self.player.position[0]
            dy = self.opponent.position[1] - self.player.position[1]
            dist = math.sqrt(dx**2 + dy**2)
            if dist > 0:
                # Strafe perpendicular
                perp_x = -dy / dist
                perp_y = dx / dist
                # Add slight inward bias to prevent drifting away
                self.player.input_move_dir = [perp_x * 0.8 + dx/dist * 0.2, perp_y * 0.8 + dy/dist * 0.2]

    def _move_towards_opponent(self):
        """Move directly towards opponent"""
        dx = self.opponent.position[0] - self.player.position[0]
        dy = self.opponent.position[1] - self.player.position[1]
        dist = math.sqrt(dx**2 + dy**2)
        if dist > 0:
            self.player.input_move_dir = [dx/dist, dy/dist]

    def _get_distance_to_opponent(self) -> float:
        """Calculate distance to opponent"""
        dx = self.opponent.position[0] - self.player.position[0]
        dy = self.opponent.position[1] - self.player.position[1]
        return math.sqrt(dx**2 + dy**2)


def create_pvp_ai(player, opponent, skill_level: float = 0.85, class_type: str = "Hunter") -> PvPAI:
    """
    Factory function to create PvP AI with appropriate playstyle based on class

    Args:
        player: The player entity to control
        opponent: The opponent entity
        skill_level: AI skill level (0-1)
        class_type: Character class to determine playstyle

    Returns:
        Configured PvPAI instance
    """
    # Map class types to playstyles
    class_playstyle_map = {
        "Hunter": "balanced",
        "Warrior": "aggressive",
        "Knight": "defensive",
        "Tank": "defensive",
        "Rogue": "technical",
        "Berserker": "aggressive",
        "Glass Cannon": "aggressive",
        "Speedster": "technical"
    }

    playstyle = class_playstyle_map.get(class_type, "balanced")
    return PvPAI(player, opponent, skill_level, playstyle)
