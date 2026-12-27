"""
FSM for complex action sequences (used within Behavior Tree)
"""

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Optional, Dict
from enum import Enum

if TYPE_CHECKING:
    from src.entities.hybrid_monster import HybridMonster


class ActionState(ABC):
    """Base state for action FSM"""

    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def enter(self, monster: 'HybridMonster') -> None:
        """Called when entering this state"""
        pass

    @abstractmethod
    def update(self, monster: 'HybridMonster', delta_time: float) -> str:
        """
        Update state, returns next state name or 'COMPLETE' or 'FAILED'
        """
        pass

    @abstractmethod
    def exit(self, monster: 'HybridMonster') -> None:
        """Called when exiting this state"""
        pass

    def __str__(self) -> str:
        return self.name


class ActionFSM:
    """FSM for managing complex action sequences"""

    def __init__(self, name: str):
        self.name = name
        self.states: Dict[str, ActionState] = {}
        self.current_state: Optional[ActionState] = None
        self.initial_state: Optional[str] = None
        self.is_complete = False
        self.is_failed = False

    def add_state(self, state: ActionState, is_initial: bool = False):
        """Add a state to the FSM"""
        self.states[state.name] = state
        if is_initial:
            self.initial_state = state.name

    def start(self, monster: 'HybridMonster'):
        """Start the FSM"""
        if not self.initial_state or self.initial_state not in self.states:
            self.is_failed = True
            return

        self.is_complete = False
        self.is_failed = False
        self.current_state = self.states[self.initial_state]
        self.current_state.enter(monster)
        print(f"  [FSM] {self.name} started: {self.current_state.name}")

    def update(self, monster: 'HybridMonster', delta_time: float) -> bool:
        """
        Update FSM, returns True if still running
        """
        if self.is_complete or self.is_failed or not self.current_state:
            return False

        # Update current state
        next_state_name = self.current_state.update(monster, delta_time)

        # Check for completion or failure
        if next_state_name == 'COMPLETE':
            self.current_state.exit(monster)
            self.is_complete = True
            print(f"  [FSM] {self.name} completed!")
            return False
        elif next_state_name == 'FAILED':
            self.current_state.exit(monster)
            self.is_failed = True
            print(f"  [FSM] {self.name} failed!")
            return False
        elif next_state_name != self.current_state.name:
            # Transition to new state
            old_state = self.current_state
            old_state.exit(monster)

            if next_state_name in self.states:
                self.current_state = self.states[next_state_name]
                self.current_state.enter(monster)
                print(f"  [FSM] {self.name}: {old_state.name} → {self.current_state.name}")
            else:
                self.is_failed = True
                return False

        return True

    def reset(self):
        """Reset FSM to initial state"""
        self.current_state = None
        self.is_complete = False
        self.is_failed = False


# ==================== Example Attack Combo FSM States ====================

class ComboWindupState(ActionState):
    """Wind up for attack combo"""

    def __init__(self):
        super().__init__("Windup")
        self.elapsed = 0
        self.windup_time = 0.5

    def enter(self, monster: 'HybridMonster') -> None:
        self.elapsed = 0
        monster.velocity = [0, 0]
        print(f"    -> {monster.name} winds up attack...")

    def update(self, monster: 'HybridMonster', delta_time: float) -> str:
        self.elapsed += delta_time

        if self.elapsed >= self.windup_time:
            return "Strike1"

        return "Windup"

    def exit(self, monster: 'HybridMonster') -> None:
        pass


class ComboStrike1State(ActionState):
    """First strike in combo"""

    def __init__(self, damage: float = 30):
        super().__init__("Strike1")
        self.damage = damage
        self.elapsed = 0
        self.strike_time = 0.4
        self.struck = False

    def enter(self, monster: 'HybridMonster') -> None:
        self.elapsed = 0
        self.struck = False
        monster.velocity = [0, 0]

    def update(self, monster: 'HybridMonster', delta_time: float) -> str:
        if not self.struck:
            print(f"    => Strike 1! ({self.damage} dmg)")
            self.struck = True

        self.elapsed += delta_time

        if self.elapsed >= self.strike_time:
            return "Strike2"

        return "Strike1"

    def exit(self, monster: 'HybridMonster') -> None:
        pass


class ComboStrike2State(ActionState):
    """Second strike in combo"""

    def __init__(self, damage: float = 40):
        super().__init__("Strike2")
        self.damage = damage
        self.elapsed = 0
        self.strike_time = 0.4
        self.struck = False

    def enter(self, monster: 'HybridMonster') -> None:
        self.elapsed = 0
        self.struck = False

    def update(self, monster: 'HybridMonster', delta_time: float) -> str:
        if not self.struck:
            print(f"    => Strike 2! ({self.damage} dmg)")
            self.struck = True

        self.elapsed += delta_time

        if self.elapsed >= self.strike_time:
            return "Finisher"

        return "Strike2"

    def exit(self, monster: 'HybridMonster') -> None:
        pass


class ComboFinisherState(ActionState):
    """Final powerful strike"""

    def __init__(self, damage: float = 60):
        super().__init__("Finisher")
        self.damage = damage
        self.elapsed = 0
        self.strike_time = 0.6
        self.struck = False

    def enter(self, monster: 'HybridMonster') -> None:
        self.elapsed = 0
        self.struck = False

    def update(self, monster: 'HybridMonster', delta_time: float) -> str:
        if not self.struck:
            print(f"    => FINISHER! ({self.damage} dmg)")
            self.struck = True

        self.elapsed += delta_time

        if self.elapsed >= self.strike_time:
            return "Recovery"

        return "Finisher"

    def exit(self, monster: 'HybridMonster') -> None:
        pass


class ComboRecoveryState(ActionState):
    """Recovery after combo"""

    def __init__(self):
        super().__init__("Recovery")
        self.elapsed = 0
        self.recovery_time = 0.5

    def enter(self, monster: 'HybridMonster') -> None:
        self.elapsed = 0
        monster.velocity = [0, 0]

    def update(self, monster: 'HybridMonster', delta_time: float) -> str:
        self.elapsed += delta_time

        if self.elapsed >= self.recovery_time:
            return "COMPLETE"

        return "Recovery"

    def exit(self, monster: 'HybridMonster') -> None:
        pass


# ==================== Charge Attack FSM States ====================

class ChargeWindupState(ActionState):
    """Wind up for charge attack"""

    def __init__(self):
        super().__init__("ChargeWindup")
        self.elapsed = 0
        self.windup_time = 0.8

    def enter(self, monster: 'HybridMonster') -> None:
        self.elapsed = 0
        monster.velocity = [0, 0]
        print(f"    -> {monster.name} prepares to charge...")

    def update(self, monster: 'HybridMonster', delta_time: float) -> str:
        self.elapsed += delta_time

        if self.elapsed >= self.windup_time:
            return "Charging"

        return "ChargeWindup"

    def exit(self, monster: 'HybridMonster') -> None:
        pass


class ChargingState(ActionState):
    """Actually charging forward"""

    def __init__(self, damage: float = 80, charge_speed: float = 150):
        super().__init__("Charging")
        self.damage = damage
        self.charge_speed = charge_speed
        self.elapsed = 0
        self.charge_duration = 1.5
        self.hit = False

    def enter(self, monster: 'HybridMonster') -> None:
        self.elapsed = 0
        self.hit = False
        print(f"    => CHARGING!")

    def update(self, monster: 'HybridMonster', delta_time: float) -> str:
        import math

        # Move toward target
        if monster.target:
            dx = monster.target.position[0] - monster.position[0]
            dy = monster.target.position[1] - monster.position[1]
            distance = math.sqrt(dx**2 + dy**2)

            if distance > 1:
                monster.velocity = [
                    (dx / distance) * self.charge_speed,
                    (dy / distance) * self.charge_speed
                ]
            else:
                monster.velocity = [0, 0]

            # Check for hit
            if distance < 50 and not self.hit:
                print(f"    => CHARGE HIT! ({self.damage} dmg)")
                self.hit = True

        self.elapsed += delta_time

        if self.elapsed >= self.charge_duration:
            return "ChargeRecovery"

        return "Charging"

    def exit(self, monster: 'HybridMonster') -> None:
        monster.velocity = [0, 0]


class ChargeRecoveryState(ActionState):
    """Recovery after charge"""

    def __init__(self):
        super().__init__("ChargeRecovery")
        self.elapsed = 0
        self.recovery_time = 1.0

    def enter(self, monster: 'HybridMonster') -> None:
        self.elapsed = 0
        monster.velocity = [0, 0]
        print(f"    -> Recovering from charge...")

    def update(self, monster: 'HybridMonster', delta_time: float) -> str:
        self.elapsed += delta_time

        if self.elapsed >= self.recovery_time:
            return "COMPLETE"

        return "ChargeRecovery"

    def exit(self, monster: 'HybridMonster') -> None:
        pass


# ==================== FSM Factory ====================

def create_three_hit_combo_fsm() -> ActionFSM:
    """Create a 3-hit combo attack FSM"""
    fsm = ActionFSM("3-Hit Combo")

    fsm.add_state(ComboWindupState(), is_initial=True)
    fsm.add_state(ComboStrike1State(damage=30))
    fsm.add_state(ComboStrike2State(damage=40))
    fsm.add_state(ComboFinisherState(damage=60))
    fsm.add_state(ComboRecoveryState())

    return fsm


def create_charge_attack_fsm() -> ActionFSM:
    """Create a charge attack FSM"""
    fsm = ActionFSM("Charge Attack")

    fsm.add_state(ChargeWindupState(), is_initial=True)
    fsm.add_state(ChargingState(damage=80, charge_speed=150))
    fsm.add_state(ChargeRecoveryState())

    return fsm
