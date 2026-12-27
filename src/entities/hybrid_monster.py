"""
Hybrid Monster: Uses Behavior Tree for high-level decisions,
                FSM for complex action execution
"""

from typing import Optional, Tuple
import math
from src.ai.bt_node import BTNode, NodeStatus
from src.ai.blackboard import Blackboard


class Entity:
    """Base entity class for all game objects"""
    def __init__(self, name: str, position: Tuple[float, float]):
        self.name = name
        self.position = list(position)
        self.velocity = [0.0, 0.0]

    def update(self, delta_time: float):
        """Update entity position"""
        self.position[0] += self.velocity[0] * delta_time
        self.position[1] += self.velocity[1] * delta_time


class HybridMonster(Entity):
    """Monster using hybrid BT + FSM architecture"""

    def __init__(
        self,
        name: str,
        position: Tuple[float, float],
        behavior_tree: BTNode,
        health: float = 300,
        attack_damage: float = 20,
        move_speed: float = 60,
        detection_range: float = 200,
        attack_range: float = 40
    ):
        super().__init__(name, position)

        # Stats
        self.max_health = health
        self.health = health
        self.attack_damage = attack_damage
        self.move_speed = move_speed
        self.detection_range = detection_range
        self.attack_range = attack_range

        # AI Systems
        self.target: Optional[Entity] = None
        self.behavior_tree = behavior_tree  # High-level decision making
        self.blackboard = Blackboard()

        # Current FSM (if executing complex action)
        self.current_fsm = None

        # Tracking for visualization
        self.current_bt_behavior = "Idle"
        self.current_fsm_state = None

        # Game clock (seconds) - lets BT cooldowns count real time
        self.elapsed_time = 0.0
        self.last_delta_time = 0.0

    def set_target(self, target: Optional[Entity]) -> None:
        """Set the monster's target"""
        self.target = target
        self.blackboard.set('target', target)

    def get_distance_to_target(self) -> float:
        """Calculate distance to current target"""
        if not self.target:
            return float('inf')

        dx = self.target.position[0] - self.position[0]
        dy = self.target.position[1] - self.position[1]
        return math.sqrt(dx**2 + dy**2)

    def get_health_percent(self) -> float:
        """Get health percentage"""
        return self.health / self.max_health

    def take_damage(self, damage: float) -> None:
        """Take damage"""
        self.health -= damage
        print(f"  -> {self.name} takes {damage} damage! (HP: {self.health:.0f}/{self.max_health:.0f})")

        if self.health <= 0:
            self.health = 0
            print(f"  -> {self.name} has been defeated!")

    def update(self, delta_time: float) -> None:
        """Update AI and position"""
        if self.health <= 0:
            self.velocity = [0, 0]
            return

        self.elapsed_time += delta_time
        self.last_delta_time = delta_time

        # Update behavior tree (high-level decisions)
        # BT might start FSM actions via ExecuteFSMAction nodes
        self.behavior_tree.tick(self, delta_time)

        # Track current behavior for visualization
        self._update_behavior_tracking()

        # Update position
        super().update(delta_time)

    def _update_behavior_tracking(self):
        """Track current behavior for visualization"""
        # Find active BT node
        bt_node = self._find_active_node(self.behavior_tree)
        if bt_node:
            self.current_bt_behavior = bt_node.name

            # Check if it's an FSM node with active FSM
            if hasattr(bt_node, 'current_fsm') and bt_node.current_fsm:
                fsm = bt_node.current_fsm
                if fsm.current_state:
                    self.current_fsm_state = f"{fsm.name}: {fsm.current_state.name}"
                else:
                    self.current_fsm_state = None
            else:
                self.current_fsm_state = None
        else:
            self.current_bt_behavior = "Idle"
            self.current_fsm_state = None

    def _find_active_node(self, node: BTNode) -> Optional[BTNode]:
        """Find the currently active/running leaf node"""
        if node.status == NodeStatus.RUNNING:
            # Check if it's a composite/decorator with children
            if hasattr(node, 'children'):
                for child in node.children:
                    result = self._find_active_node(child)
                    if result:
                        return result
            elif hasattr(node, 'child') and node.child:
                result = self._find_active_node(node.child)
                if result:
                    return result

            # If no running children, this is the active node
            return node

        return None

    def __str__(self) -> str:
        fsm_str = f" | FSM: {self.current_fsm_state}" if self.current_fsm_state else ""
        return (f"{self.name} [HP: {self.health:.0f}/{self.max_health:.0f}] "
                f"at {[f'{p:.0f}' for p in self.position]} - "
                f"BT: {self.current_bt_behavior}{fsm_str}")
