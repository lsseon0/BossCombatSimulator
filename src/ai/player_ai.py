"""
AI controller for player - simulates skilled player reactions
"""

import random
import math


class PlayerAI:
    """
    AI that controls player to demonstrate combat mechanics
    Reacts to boss telegraphs and finds attack windows
    """

    def __init__(self, player, boss, dodge_chance: float = 0.85):
        self.player = player
        self.boss = boss

        # AI parameters (skill level)
        self.dodge_chance = dodge_chance  # 0-1, probability to dodge attacks
        self.dodge_reaction_time = 0.3  # seconds to react to telegraph
        self.parry_reaction_time = 0.15  # tighter timing for parry
        self.aggression = 0.6  # 0-1, how often to attack during openings
        self.stamina_reserve = 30  # Keep reserve for emergency dodges (reduced from 40)

        # State tracking
        self.last_telegraph_time = 0
        self.last_attack_time = 0
        self.last_heal_time = 0
        self.is_reacting = False
        self.reaction_timer = 0
        self.chosen_reaction = None

        # Decision tracking for visualization
        self.decision_nodes = {}
        self.active_decision_path = []
        self.last_decision = None
        self.decision_details = {}

    def update(self, delta_time: float, current_time: float):
        """Update AI decision making"""
        # Reset player inputs
        self.player.input_dodge = False
        self.player.input_parry = False
        self.player.input_attack = False
        self.player.input_move_dir = [0, 0]

        # Reset decision tracking for this frame
        self.decision_nodes = {}
        self.active_decision_path = []
        self.decision_details = {}

        # Auto-heal every 20 seconds (30% HP)
        if current_time - self.last_heal_time >= 20.0:
            self._try_heal()
            self.last_heal_time = current_time

        # Can't act if stunned or already acting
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

            # Fire on the tick closest to the planned moment
            if self.reaction_timer <= delta_time * 0.5:
                self._execute_reaction()
                self.is_reacting = False
                # Don't return - continue to check for openings!
            else:
                return  # Still waiting for reaction

        # Check for boss telegraph (incoming attack) - highest priority
        has_telegraph = bool(self.boss.current_telegraph)
        self.decision_nodes['check_telegraph'] = 'active' if has_telegraph else 'inactive'
        self.decision_details['check_telegraph'] = {
            'telegraph': str(self.boss.current_telegraph) if has_telegraph else 'None',
            'result': has_telegraph
        }

        if has_telegraph:
            self.active_decision_path = ['check_telegraph', 'react_to_telegraph']
            self.last_decision = 'react_to_telegraph'
            self._react_to_telegraph(current_time)
            return

        # Check for attack window (boss vulnerable OR not attacking) - second priority
        is_vulnerable = self.boss.is_vulnerable
        self.decision_nodes['check_boss_vulnerable'] = 'active' if is_vulnerable else 'inactive'
        self.decision_details['check_boss_vulnerable'] = {
            'boss_state': self.boss.state.value if hasattr(self.boss, 'state') else 'Unknown',
            'result': is_vulnerable
        }

        if is_vulnerable:
            self.active_decision_path = ['check_boss_vulnerable', 'exploit_opening']
            self.last_decision = 'exploit_opening'
            self._exploit_opening(current_time)
            return

        # NEW: Try to attack even when boss is not vulnerable (but not telegraphing)
        distance = self._get_distance_to_boss()
        can_proactive_attack = (distance <= 110 and self.player.stamina >= 50 and
                                self.player.can_attack() and
                                current_time - self.last_attack_time >= 1.0)

        self.decision_nodes['check_proactive_attack'] = 'active' if can_proactive_attack else 'inactive'
        self.decision_details['check_proactive_attack'] = {
            'distance': f"{distance:.0f}",
            'stamina': f"{self.player.stamina:.0f}",
            'cooldown': f"{current_time - self.last_attack_time:.1f}s",
            'result': can_proactive_attack
        }

        if can_proactive_attack:
            self.active_decision_path = ['check_proactive_attack', 'proactive_attack']
            self.last_decision = 'proactive_attack'
            self.player.attack_target = self.boss
            self.player.input_attack = True
            self.last_attack_time = current_time
            print(f"  [AI] Proactive attack! (dist: {distance:.0f}, stamina: {self.player.stamina:.0f})")
            return

        # Aggressive positioning - try to bait boss attacks when stamina is good
        if self.player.stamina >= 70:
            self.active_decision_path = ['aggressive_positioning']
            self.last_decision = 'aggressive_positioning'
            self.decision_nodes['aggressive_positioning'] = 'active'
            self.decision_details['aggressive_positioning'] = {
                'stamina': f"{self.player.stamina:.0f}",
                'distance': f"{distance:.0f}"
            }
            self._aggressive_positioning()
        else:
            # Default behavior - maintain safe distance
            self.active_decision_path = ['maintain_distance']
            self.last_decision = 'maintain_distance'
            self.decision_nodes['maintain_distance'] = 'active'
            self.decision_details['maintain_distance'] = {
                'stamina': f"{self.player.stamina:.0f}",
                'distance': f"{distance:.0f}"
            }
            self._maintain_distance()

    def _react_to_telegraph(self, current_time: float):
        """React to incoming boss attack"""
        # Don't react if already reacting
        if current_time - self.last_telegraph_time < 0.5:
            return

        self.last_telegraph_time = current_time

        # Dodge chance check - AI might fail to react!
        if random.random() > self.dodge_chance:
            print(f"  [AI] Failed to react! (dodge chance: {self.dodge_chance*100:.0f}%)")
            return

        telegraph = self.boss.current_telegraph
        # Read the telegraph: unparryable attacks (grabs, slams, AOE) must be dodged
        parryable = getattr(self.boss, 'current_attack_parryable', True)
        can_parry_now = (parryable and
                         self.player.stamina >= self.player.parry_stamina_cost and
                         self.player.can_parry())
        can_dodge_now = (self.player.stamina >= self.player.dodge_stamina_cost and
                         self.player.can_dodge())

        # Check current stamina situation
        is_low_stamina = self.player.stamina < 50

        # Decision based on danger level (parry only when the attack allows it)
        if telegraph == "LETHAL":
            # Dodge lethal attacks; parry only as a last resort if parryable
            if can_dodge_now:
                self._choose('dodge')
            elif can_parry_now:
                self._choose('parry')
                print(f"  [AI] Can't dodge LETHAL - risking a parry ({self.player.stamina:.0f} stamina)")

        elif telegraph == "HIGH":
            # Prefer dodge, but parry to save stamina when low (if parryable)
            if is_low_stamina and can_parry_now:
                self._choose('parry')
                print(f"  [AI] Low stamina! Parrying HIGH to save stamina ({self.player.stamina:.0f})")
            elif can_dodge_now:
                self._choose('dodge')

        elif telegraph in ("MEDIUM", "LOW"):
            # Prefer parry to save stamina; dodge if the attack can't be parried
            if can_parry_now:
                self._choose('parry')
            elif can_dodge_now:
                self._choose('dodge')

    def _choose(self, reaction: str):
        """Queue a dodge/parry, timed so the hit lands inside the i-frames / parry window.

        The reaction delay is the fastest the AI can respond; if the boss exposes
        when the hit lands (boss.next_hit_at), the AI waits until the hit falls in
        the middle of its i-frames or parry window instead of pressing too early.
        """
        self.chosen_reaction = reaction
        min_delay = self.dodge_reaction_time if reaction == 'dodge' else self.parry_reaction_time
        delay = min_delay

        hit_at = getattr(self.boss, 'next_hit_at', None)
        now = getattr(self.boss, 'elapsed_time', None)
        if hit_at is not None and now is not None:
            time_to_hit = hit_at - now
            active = self.player.iframe_duration if reaction == 'dodge' else self.player.parry_window
            delay = max(min_delay, time_to_hit - active / 2)

        self.reaction_timer = delay
        self.is_reacting = True

    def _execute_reaction(self):
        """Execute chosen reaction"""
        if self.chosen_reaction == 'dodge':
            # Dodge away from boss
            dx = self.player.position[0] - self.boss.position[0]
            dy = self.player.position[1] - self.boss.position[1]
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

    def _exploit_opening(self, current_time: float):
        """Attack during boss opening"""
        # Don't spam attacks (but reduced cooldown)
        if current_time - self.last_attack_time < 0.2:
            return

        # Check stamina reserve - more lenient now (30 + 20 = 50)
        if self.player.stamina < self.stamina_reserve + self.player.attack_stamina_cost:
            # Low stamina warning (only print at very low stamina)
            if self.player.stamina < 25:
                print(f"  [AI] Too low stamina to attack! ({self.player.stamina:.0f}) - Staying safe")
            return

        # Check aggression roll - VERY aggressive during openings!
        if random.random() > 0.98:  # 98% chance to attack
            return

        # Check distance - match boss attack range
        distance = self._get_distance_to_boss()
        if distance > 110:  # Match boss range (120 with small buffer)
            # Move closer first
            self._move_towards_boss()
            return

        # Attack!
        if self.player.can_attack():
            self.player.attack_target = self.boss  # Set target
            self.player.input_attack = True
            self.last_attack_time = current_time
            print(f"  [AI] PUNISH! Attacking during opening! (dist: {distance:.0f}, stamina: {self.player.stamina:.0f})")

    def _maintain_distance(self):
        """Maintain optimal distance from boss"""
        distance = self._get_distance_to_boss()
        optimal_distance = 100  # Stay within boss attack range (120) but safe

        # Move towards boss if too far
        if distance > optimal_distance + 30:
            self._move_towards_boss()

        # Move away if too close (danger zone)
        elif distance < optimal_distance - 30:
            dx = self.player.position[0] - self.boss.position[0]
            dy = self.player.position[1] - self.boss.position[1]
            dist = math.sqrt(dx**2 + dy**2)
            if dist > 0:
                self.player.input_move_dir = [dx/dist, dy/dist]

        # Circle if at good distance
        else:
            dx = self.boss.position[0] - self.player.position[0]
            dy = self.boss.position[1] - self.player.position[1]
            dist = math.sqrt(dx**2 + dy**2)
            if dist > 0:
                # Perpendicular direction for circling
                perp_x = -dy / dist
                perp_y = dx / dist
                self.player.input_move_dir = [perp_x, perp_y]

    def _move_towards_boss(self):
        """Helper: Move directly towards boss"""
        dx = self.boss.position[0] - self.player.position[0]
        dy = self.boss.position[1] - self.player.position[1]
        dist = math.sqrt(dx**2 + dy**2)
        if dist > 0:
            self.player.input_move_dir = [dx/dist, dy/dist]

    def _get_distance_to_boss(self) -> float:
        """Calculate distance to boss"""
        dx = self.boss.position[0] - self.player.position[0]
        dy = self.boss.position[1] - self.player.position[1]
        return math.sqrt(dx**2 + dy**2)

    def _try_heal(self):
        """Auto-heal 30% HP"""
        heal_amount = self.player.max_health * 0.3
        old_health = self.player.health
        self.player.health = min(self.player.max_health, self.player.health + heal_amount)
        actual_heal = self.player.health - old_health
        if actual_heal > 0:
            print(f"  [HEAL] {self.player.name} heals {actual_heal:.0f} HP! ({self.player.health:.0f}/{self.player.max_health})")

    def _aggressive_positioning(self):
        """
        Aggressive positioning to bait boss attacks
        Stay closer when stamina is high to encourage boss to attack
        """
        distance = self._get_distance_to_boss()
        bait_distance = 95  # Closer than normal (100)

        if distance > bait_distance + 10:
            # Move in aggressively
            self._move_towards_boss()
            if distance > bait_distance + 30:
                print(f"  [AI] Moving in aggressively to bait attack! (stamina: {self.player.stamina:.0f})")
        elif distance < bait_distance - 20:
            # Too close, back off slightly
            dx = self.player.position[0] - self.boss.position[0]
            dy = self.player.position[1] - self.boss.position[1]
            dist = math.sqrt(dx**2 + dy**2)
            if dist > 0:
                self.player.input_move_dir = [dx/dist, dy/dist]
        else:
            # Perfect bait range - strafe around boss
            dx = self.boss.position[0] - self.player.position[0]
            dy = self.boss.position[1] - self.player.position[1]
            dist = math.sqrt(dx**2 + dy**2)
            if dist > 0:
                # Strafe perpendicular
                perp_x = -dy / dist
                perp_y = dx / dist
                self.player.input_move_dir = [perp_x, perp_y]
