"""
Leaf Nodes - Action and Condition nodes (no children)
"""

import math
import random
from typing import TYPE_CHECKING
from src.ai.bt_node import BTNode, NodeStatus

if TYPE_CHECKING:
    from bt_monster import BTMonster


# ==================== Condition Nodes ====================

class CheckHealth(BTNode):
    """Check if monster health is above/below threshold"""

    def __init__(self, name: str = "CheckHealth", threshold: float = 0.5, above: bool = True):
        super().__init__(name)
        self.threshold = threshold  # Percentage (0.0 to 1.0)
        self.above = above  # True = check if above, False = check if below

    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        health_percent = monster.health / monster.max_health

        if self.above:
            result = health_percent > self.threshold
        else:
            result = health_percent < self.threshold

        self.status = NodeStatus.SUCCESS if result else NodeStatus.FAILURE
        return self.status


class CheckPhase(BTNode):
    """Succeeds when the monster's current phase is at least min_phase.

    Monsters without a phase system count as phase 1.
    """

    def __init__(self, name: str = "CheckPhase", min_phase: int = 1):
        super().__init__(name)
        self.min_phase = min_phase

    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        phase = getattr(monster, 'current_phase', 1)
        self.status = NodeStatus.SUCCESS if phase >= self.min_phase else NodeStatus.FAILURE
        return self.status


class CheckDistance(BTNode):
    """Check if target is within specified distance"""

    def __init__(self, name: str = "CheckDistance", distance: float = 100, closer: bool = True):
        super().__init__(name)
        self.distance = distance
        self.closer = closer  # True = check if closer, False = check if farther

    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        if not monster.target:
            self.status = NodeStatus.FAILURE
            return NodeStatus.FAILURE

        actual_distance = monster.get_distance_to_target()

        if self.closer:
            result = actual_distance <= self.distance
        else:
            result = actual_distance > self.distance

        self.status = NodeStatus.SUCCESS if result else NodeStatus.FAILURE
        return self.status


class HasTarget(BTNode):
    """Check if monster has a target"""

    def __init__(self, name: str = "HasTarget"):
        super().__init__(name)

    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        self.status = NodeStatus.SUCCESS if monster.target else NodeStatus.FAILURE
        return self.status


class IsTargetVisible(BTNode):
    """Check if target is within detection range"""

    def __init__(self, name: str = "IsTargetVisible"):
        super().__init__(name)

    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        if not monster.target:
            self.status = NodeStatus.FAILURE
            return NodeStatus.FAILURE

        distance = monster.get_distance_to_target()
        self.status = NodeStatus.SUCCESS if distance <= monster.detection_range else NodeStatus.FAILURE
        return self.status


class RandomCondition(BTNode):
    """Random success/failure with specified probability"""

    def __init__(self, name: str = "RandomCondition", success_probability: float = 0.5):
        super().__init__(name)
        self.success_probability = success_probability

    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        result = random.random() < self.success_probability
        self.status = NodeStatus.SUCCESS if result else NodeStatus.FAILURE
        return self.status


# ==================== Action Nodes ====================

class MoveToTarget(BTNode):
    """Move towards target"""

    def __init__(self, name: str = "MoveToTarget", speed_multiplier: float = 1.0):
        super().__init__(name)
        self.speed_multiplier = speed_multiplier

    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        if not monster.target:
            monster.velocity = [0, 0]
            self.status = NodeStatus.FAILURE
            return NodeStatus.FAILURE

        dx = monster.target.position[0] - monster.position[0]
        dy = monster.target.position[1] - monster.position[1]
        distance = math.sqrt(dx**2 + dy**2)

        if distance > 1:
            speed = monster.move_speed * self.speed_multiplier
            monster.velocity = [
                (dx / distance) * speed,
                (dy / distance) * speed
            ]
            self.status = NodeStatus.RUNNING
            return NodeStatus.RUNNING
        else:
            monster.velocity = [0, 0]
            self.status = NodeStatus.SUCCESS
            return NodeStatus.SUCCESS


class MoveToPosition(BTNode):
    """Move to a specific position stored in blackboard"""

    def __init__(self, name: str = "MoveToPosition", blackboard_key: str = "target_position"):
        super().__init__(name)
        self.blackboard_key = blackboard_key

    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        target_pos = monster.blackboard.get(self.blackboard_key)

        if not target_pos:
            monster.velocity = [0, 0]
            self.status = NodeStatus.FAILURE
            return NodeStatus.FAILURE

        dx = target_pos[0] - monster.position[0]
        dy = target_pos[1] - monster.position[1]
        distance = math.sqrt(dx**2 + dy**2)

        if distance > 5:  # Close enough threshold
            monster.velocity = [
                (dx / distance) * monster.move_speed,
                (dy / distance) * monster.move_speed
            ]
            self.status = NodeStatus.RUNNING
            return NodeStatus.RUNNING
        else:
            monster.velocity = [0, 0]
            self.status = NodeStatus.SUCCESS
            return NodeStatus.SUCCESS


class SetRandomPosition(BTNode):
    """Set a random patrol position in blackboard"""

    def __init__(self, name: str = "SetRandomPosition", radius: float = 100, blackboard_key: str = "target_position"):
        super().__init__(name)
        self.radius = radius
        self.blackboard_key = blackboard_key

    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        angle = random.uniform(0, 2 * math.pi)
        distance = random.uniform(20, self.radius)

        target_pos = [
            monster.position[0] + math.cos(angle) * distance,
            monster.position[1] + math.sin(angle) * distance
        ]

        monster.blackboard.set(self.blackboard_key, target_pos)
        self.status = NodeStatus.SUCCESS
        return NodeStatus.SUCCESS


class Wait(BTNode):
    """Wait for specified duration"""

    def __init__(self, name: str = "Wait", duration: float = 1.0):
        super().__init__(name)
        self.duration = duration
        self.elapsed = 0

    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        self.elapsed += delta_time
        monster.velocity = [0, 0]

        if self.elapsed >= self.duration:
            self.elapsed = 0
            self.status = NodeStatus.SUCCESS
            return NodeStatus.SUCCESS

        self.status = NodeStatus.RUNNING
        return NodeStatus.RUNNING

    def reset(self):
        super().reset()
        self.elapsed = 0


class Attack(BTNode):
    """Perform attack action"""

    def __init__(self, name: str = "Attack", attack_duration: float = 1.0):
        super().__init__(name)
        self.attack_duration = attack_duration
        self.elapsed = 0
        self.attacked = False

    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        if not monster.target:
            self.reset()
            self.status = NodeStatus.FAILURE
            return NodeStatus.FAILURE

        monster.velocity = [0, 0]

        # Deal damage at start of attack
        if not self.attacked:
            print(f"  -> {monster.name} attacks {monster.target.name} for {monster.attack_damage} damage!")
            monster.blackboard.set('last_attack_time', 0)  # Reset attack timer
            self.attacked = True

        self.elapsed += delta_time

        if self.elapsed >= self.attack_duration:
            self.reset()
            self.status = NodeStatus.SUCCESS
            return NodeStatus.SUCCESS

        self.status = NodeStatus.RUNNING
        return NodeStatus.RUNNING

    def reset(self):
        super().reset()
        self.elapsed = 0
        self.attacked = False


class Flee(BTNode):
    """Flee away from target"""

    def __init__(self, name: str = "Flee", flee_distance: float = 150):
        super().__init__(name)
        self.flee_distance = flee_distance

    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        if not monster.target:
            monster.velocity = [0, 0]
            self.status = NodeStatus.FAILURE
            return NodeStatus.FAILURE

        dx = monster.position[0] - monster.target.position[0]
        dy = monster.position[1] - monster.target.position[1]
        distance = math.sqrt(dx**2 + dy**2)

        if distance < self.flee_distance:
            # Move away from target
            if distance > 0:
                speed = monster.move_speed * 1.2  # Flee faster
                monster.velocity = [
                    (dx / distance) * speed,
                    (dy / distance) * speed
                ]
            self.status = NodeStatus.RUNNING
            return NodeStatus.RUNNING
        else:
            monster.velocity = [0, 0]
            self.status = NodeStatus.SUCCESS
            return NodeStatus.SUCCESS


class CircleTarget(BTNode):
    """Circle around target at specified distance"""

    def __init__(self, name: str = "CircleTarget", circle_distance: float = 80):
        super().__init__(name)
        self.circle_distance = circle_distance
        self.angle = 0

    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        if not monster.target:
            monster.velocity = [0, 0]
            self.status = NodeStatus.FAILURE
            return NodeStatus.FAILURE

        # Calculate perpendicular movement to circle
        dx = monster.target.position[0] - monster.position[0]
        dy = monster.target.position[1] - monster.position[1]
        distance = math.sqrt(dx**2 + dy**2)

        if distance < 1:
            self.status = NodeStatus.RUNNING
            return NodeStatus.RUNNING

        # Perpendicular direction (rotate 90 degrees)
        perp_x = -dy / distance
        perp_y = dx / distance

        # Adjust based on distance to target
        radial_component = (self.circle_distance - distance) / self.circle_distance

        # Combine tangential (circling) and radial (distance adjustment) movement
        move_x = perp_x * 0.7 + (dx / distance) * radial_component * 0.3
        move_y = perp_y * 0.7 + (dy / distance) * radial_component * 0.3

        # Normalize and apply speed
        move_length = math.sqrt(move_x**2 + move_y**2)
        if move_length > 0:
            monster.velocity = [
                (move_x / move_length) * monster.move_speed,
                (move_y / move_length) * monster.move_speed
            ]

        self.status = NodeStatus.RUNNING
        return NodeStatus.RUNNING


class Log(BTNode):
    """Log a message (for debugging)"""

    def __init__(self, name: str = "Log", message: str = ""):
        super().__init__(name)
        self.message = message

    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        print(f"  [LOG] {monster.name}: {self.message}")
        self.status = NodeStatus.SUCCESS
        return NodeStatus.SUCCESS
