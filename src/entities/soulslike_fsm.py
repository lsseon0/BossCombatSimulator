"""
Enhanced FSM for Soulslike boss attacks with telegraphs and windows
"""

from src.entities.hybrid_fsm import ActionState, ActionFSM
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.entities.soulslike_boss import SoulslikeBoss


class AttackTelegraph(ActionState):
    """
    Telegraph/windup for attack with visual warning
    Player can see this coming and prepare to dodge/parry
    """

    def __init__(self, attack_name: str, telegraph_duration: float, danger_level: str = "MEDIUM"):
        super().__init__(f"Telegraph[{attack_name}]")
        self.attack_name = attack_name
        self.telegraph_duration = telegraph_duration
        self.danger_level = danger_level  # LOW, MEDIUM, HIGH, LETHAL
        self.elapsed = 0
        self.next_state_name = f"Execute[{attack_name}]"  # Store full state name

    def enter(self, boss: 'SoulslikeBoss') -> None:
        self.elapsed = 0
        boss.velocity = [0, 0]
        boss.current_telegraph = self.danger_level
        print(f"    [!] {boss.name} telegraphs {self.attack_name}! [{self.danger_level} DANGER]")

    def update(self, boss: 'SoulslikeBoss', delta_time: float) -> str:
        self.elapsed += delta_time

        if self.elapsed >= self.telegraph_duration:
            return self.next_state_name  # Return full state name

        return self.name

    def exit(self, boss: 'SoulslikeBoss') -> None:
        boss.current_telegraph = None


class AttackExecution(ActionState):
    """
    Execute the actual attack
    This is when damage happens
    """

    def __init__(self, attack_name: str, damage: float, execution_time: float, can_parry: bool = True):
        super().__init__(f"Execute[{attack_name}]")
        self.attack_name = attack_name
        self.damage = damage
        self.execution_time = execution_time
        self.can_parry = can_parry
        self.elapsed = 0
        self.hit_dealt = False
        self.next_state_name = f"Recovery[{attack_name}]"  # Store full state name

    def enter(self, boss: 'SoulslikeBoss') -> None:
        self.elapsed = 0
        self.hit_dealt = False
        print(f"    [X] {boss.name} executes {self.attack_name}!")

    def update(self, boss: 'SoulslikeBoss', delta_time: float) -> str:
        # Deal damage at start of execution
        if not self.hit_dealt and boss.target:
            self.hit_dealt = True
            # Check distance
            import math
            dx = boss.target.position[0] - boss.position[0]
            dy = boss.target.position[1] - boss.position[1]
            distance = math.sqrt(dx**2 + dy**2)

            if distance <= boss.attack_range:
                boss.target.take_damage(self.damage, can_parry=self.can_parry)
            else:
                print(f"    [MISS] Attack missed! Distance: {distance:.0f} > {boss.attack_range:.0f}")

        self.elapsed += delta_time

        if self.elapsed >= self.execution_time:
            return self.next_state_name  # Return full state name

        return self.name

    def exit(self, boss: 'SoulslikeBoss') -> None:
        pass


class AttackRecovery(ActionState):
    """
    Recovery after attack - THIS IS THE OPENING FOR PLAYER
    Boss is vulnerable here
    """

    def __init__(self, attack_name: str, recovery_time: float, is_punishable: bool = True):
        super().__init__(f"Recovery[{attack_name}]")
        self.attack_name = attack_name
        self.recovery_time = recovery_time
        self.is_punishable = is_punishable
        self.elapsed = 0

    def enter(self, boss: 'SoulslikeBoss') -> None:
        self.elapsed = 0
        boss.velocity = [0, 0]
        boss.is_vulnerable = self.is_punishable

        if self.is_punishable:
            print(f"    [OPENING] {boss.name} is recovering! [ATTACK WINDOW: {self.recovery_time:.1f}s]")
        else:
            print(f"    -> {boss.name} recovering...")

    def update(self, boss: 'SoulslikeBoss', delta_time: float) -> str:
        self.elapsed += delta_time

        if self.elapsed >= self.recovery_time:
            return "COMPLETE"

        return self.name

    def exit(self, boss: 'SoulslikeBoss') -> None:
        boss.is_vulnerable = False


# ==================== Boss Attack Patterns ====================

class ComboStep(ActionState):
    """Single step in a combo chain"""

    def __init__(self, step_name: str, damage: float, duration: float):
        super().__init__(step_name)
        self.damage = damage
        self.duration = duration
        self.elapsed = 0
        self.hit = False

    def enter(self, boss: 'SoulslikeBoss') -> None:
        self.elapsed = 0
        self.hit = False
        print(f"    → {self.name}!")

    def update(self, boss: 'SoulslikeBoss', delta_time: float) -> str:
        if not self.hit and boss.target:
            import math
            dx = boss.target.position[0] - boss.position[0]
            dy = boss.target.position[1] - boss.position[1]
            distance = math.sqrt(dx**2 + dy**2)

            if distance <= boss.attack_range:
                boss.target.take_damage(self.damage)
                self.hit = True
            else:
                print(f"    [MISS] Combo step missed! Distance: {distance:.0f}")

        self.elapsed += delta_time

        if self.elapsed >= self.duration:
            # Combo steps chain directly - return next state name
            return self._get_next_state()

        return self.name

    def _get_next_state(self) -> str:
        """Override in specific combo patterns"""
        return "COMPLETE"

    def exit(self, boss: 'SoulslikeBoss') -> None:
        pass


class ComboGap(ActionState):
    """
    Gap between combo hits - MINI OPENING for skilled players
    """

    def __init__(self, gap_duration: float):
        super().__init__("ComboGap")
        self.gap_duration = gap_duration
        self.elapsed = 0

    def enter(self, boss: 'SoulslikeBoss') -> None:
        self.elapsed = 0
        boss.is_vulnerable = True
        print(f"    [GAP] Brief gap! [{self.gap_duration:.2f}s window]")

    def update(self, boss: 'SoulslikeBoss', delta_time: float) -> str:
        self.elapsed += delta_time

        if self.elapsed >= self.gap_duration:
            return self._get_next_state()

        return self.name

    def _get_next_state(self) -> str:
        """Override to specify next combo step"""
        return "COMPLETE"

    def exit(self, boss: 'SoulslikeBoss') -> None:
        boss.is_vulnerable = False


# ==================== Specific Attack FSMs ====================

def create_heavy_slam_fsm() -> ActionFSM:
    """
    Heavy Slam: Long telegraph, massive damage, long recovery
    Perfect for learning boss patterns
    """
    fsm = ActionFSM("Heavy Slam")

    fsm.add_state(AttackTelegraph("Heavy Slam", telegraph_duration=1.2, danger_level="HIGH"), is_initial=True)
    fsm.add_state(AttackExecution("Heavy Slam", damage=80, execution_time=0.6, can_parry=False))
    fsm.add_state(AttackRecovery("Heavy Slam", recovery_time=2.0, is_punishable=True))

    return fsm


def create_quick_swipe_fsm() -> ActionFSM:
    """
    Quick Swipe: Short telegraph, medium damage, short recovery
    Tests reaction time
    """
    fsm = ActionFSM("Quick Swipe")

    fsm.add_state(AttackTelegraph("Quick Swipe", telegraph_duration=0.4, danger_level="MEDIUM"), is_initial=True)
    fsm.add_state(AttackExecution("Quick Swipe", damage=40, execution_time=0.3, can_parry=True))
    fsm.add_state(AttackRecovery("Quick Swipe", recovery_time=1.2, is_punishable=True))

    return fsm


def create_lethal_thrust_fsm() -> ActionFSM:
    """
    Lethal Thrust: Medium telegraph, high damage, MUST PARRY OR DODGE
    """
    fsm = ActionFSM("Lethal Thrust")

    fsm.add_state(AttackTelegraph("Lethal Thrust", telegraph_duration=0.8, danger_level="LETHAL"), is_initial=True)
    fsm.add_state(AttackExecution("Lethal Thrust", damage=120, execution_time=0.4, can_parry=True))
    fsm.add_state(AttackRecovery("Lethal Thrust", recovery_time=1.8, is_punishable=True))

    return fsm


def create_combo_chain_fsm() -> ActionFSM:
    """
    3-Hit Combo with gaps: Tests timing and stamina management
    Hit 1 → Gap → Hit 2 → Gap → Hit 3 → Big Opening
    """
    fsm = ActionFSM("Combo Chain")

    # Custom states for combo
    class Hit1(ComboStep):
        def __init__(self):
            super().__init__("Hit 1", damage=30, duration=0.4)

        def _get_next_state(self) -> str:
            return "Gap1"

    class Gap1(ComboGap):
        def __init__(self):
            super().__init__(gap_duration=0.6)

        def _get_next_state(self) -> str:
            return "Hit2"

    class Hit2(ComboStep):
        def __init__(self):
            super().__init__("Hit 2", damage=35, duration=0.4)

        def _get_next_state(self) -> str:
            return "Gap2"

    class Gap2(ComboGap):
        def __init__(self):
            super().__init__(gap_duration=0.5)

        def _get_next_state(self) -> str:
            return "Hit3"

    class Hit3(ComboStep):
        def __init__(self):
            super().__init__("Hit 3 [FINISHER]", damage=50, duration=0.6)

        def _get_next_state(self) -> str:
            return "BigRecovery"

    class BigRecovery(AttackRecovery):
        def __init__(self):
            super().__init__("Combo Chain", recovery_time=2.5, is_punishable=True)

    fsm.add_state(AttackTelegraph("Combo Chain", telegraph_duration=0.5, danger_level="MEDIUM"), is_initial=True)
    fsm.add_state(Hit1())
    fsm.add_state(Gap1())
    fsm.add_state(Hit2())
    fsm.add_state(Gap2())
    fsm.add_state(Hit3())
    fsm.add_state(BigRecovery())

    return fsm


def create_grab_attack_fsm() -> ActionFSM:
    """
    Grab Attack: MUST DODGE (cannot parry), instant kill if caught low HP
    """
    fsm = ActionFSM("Grab Attack")

    fsm.add_state(AttackTelegraph("Grab Attack", telegraph_duration=1.0, danger_level="LETHAL"), is_initial=True)
    fsm.add_state(AttackExecution("Grab Attack", damage=100, execution_time=0.5, can_parry=False))
    fsm.add_state(AttackRecovery("Grab Attack", recovery_time=2.5, is_punishable=True))

    return fsm


def create_aoe_explosion_fsm() -> ActionFSM:
    """
    AOE Explosion: Long telegraph, must dodge away, huge opening after
    """
    fsm = ActionFSM("AOE Explosion")

    fsm.add_state(AttackTelegraph("AOE Explosion", telegraph_duration=1.5, danger_level="HIGH"), is_initial=True)
    fsm.add_state(AttackExecution("AOE Explosion", damage=90, execution_time=0.7, can_parry=False))
    fsm.add_state(AttackRecovery("AOE Explosion", recovery_time=3.0, is_punishable=True))

    return fsm


def create_feint_attack_fsm() -> ActionFSM:
    """
    Feint: Short telegraph then FAST execution
    Punishes panic dodging
    """
    fsm = ActionFSM("Feint Attack")

    fsm.add_state(AttackTelegraph("Feint", telegraph_duration=0.6, danger_level="MEDIUM"), is_initial=True)
    # Very short gap before real attack
    fsm.add_state(ComboGap(gap_duration=0.3))

    class RealAttack(AttackExecution):
        def __init__(self):
            super().__init__("Feint [REAL]", damage=60, execution_time=0.2, can_parry=True)

        def enter(self, boss):
            print(f"    [FEINT!] Real attack!")
            super().enter(boss)

    fsm.add_state(RealAttack())
    fsm.add_state(AttackRecovery("Feint", recovery_time=1.5, is_punishable=True))

    return fsm


def create_basic_swipe_fsm() -> ActionFSM:
    """
    Basic Swipe: No telegraph, instant execution, low damage
    Non-targeted attack that keeps pressure on player
    Perfect for filling gaps between special attacks
    """
    fsm = ActionFSM("Basic Swipe")

    class InstantSwipe(ActionState):
        """Instant swipe with no telegraph"""
        def __init__(self):
            super().__init__("InstantSwipe")
            self.damage = 25  # Low damage
            self.elapsed = 0
            self.duration = 0.3
            self.hit = False

        def enter(self, boss: 'SoulslikeBoss') -> None:
            self.elapsed = 0
            self.hit = False
            print(f"    [SWIPE] Quick basic attack!")

        def update(self, boss: 'SoulslikeBoss', delta_time: float) -> str:
            if not self.hit and boss.target:
                import math
                dx = boss.target.position[0] - boss.position[0]
                dy = boss.target.position[1] - boss.position[1]
                distance = math.sqrt(dx**2 + dy**2)

                if distance <= boss.attack_range:
                    boss.target.take_damage(self.damage, can_parry=False)  # Cannot parry basic attacks
                    self.hit = True

            self.elapsed += delta_time

            if self.elapsed >= self.duration:
                return "QuickRecovery"

            return self.name

        def exit(self, boss: 'SoulslikeBoss') -> None:
            pass

    class QuickRecovery(ActionState):
        """Very short recovery"""
        def __init__(self):
            super().__init__("QuickRecovery")
            self.elapsed = 0
            self.duration = 0.4

        def enter(self, boss: 'SoulslikeBoss') -> None:
            self.elapsed = 0
            boss.velocity = [0, 0]

        def update(self, boss: 'SoulslikeBoss', delta_time: float) -> str:
            self.elapsed += delta_time
            if self.elapsed >= self.duration:
                return "COMPLETE"
            return self.name

        def exit(self, boss: 'SoulslikeBoss') -> None:
            pass

    fsm.add_state(InstantSwipe(), is_initial=True)
    fsm.add_state(QuickRecovery())

    return fsm
