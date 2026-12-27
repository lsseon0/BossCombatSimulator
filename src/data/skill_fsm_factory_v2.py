"""
Improved Generic FSM Factory V2
Works with unified skill table and skill groups
"""

from src.entities.hybrid_fsm import ActionFSM, ActionState
from src.data.skill_data_loader_v2 import SkillData, SkillGroup, get_skill_db
from typing import TYPE_CHECKING, Callable

if TYPE_CHECKING:
    from src.entities.soulslike_boss import SoulslikeBoss


# ==================== Generic States from Unified Data ====================

class GenericTelegraph(ActionState):
    """Generic telegraph for any attack"""

    def __init__(self, skill_data: SkillData, next_state_name: str):
        super().__init__(f"Telegraph[{skill_data.skill_name}]")
        self.skill_data = skill_data
        self.next_state_name = next_state_name
        self.elapsed = 0

    def enter(self, boss: 'SoulslikeBoss') -> None:
        self.elapsed = 0
        # Phase 3 shortens telegraphs (boss.telegraph_mult < 1.0)
        self.duration = self.skill_data.telegraph_duration * getattr(boss, 'telegraph_mult', 1.0)
        boss.velocity = [0, 0]
        boss.current_telegraph = self.skill_data.telegraph_danger
        boss.current_attack_parryable = self.skill_data.can_parry
        # Hit is dealt on the first tick of the Hit state, right after the telegraph
        # (the Hit state deals damage on its first update, one tick after the switch)
        boss.next_hit_at = getattr(boss, 'elapsed_time', 0.0) + self.duration + getattr(boss, 'last_delta_time', 0.0)
        print(f"    [!] {boss.name} telegraphs {self.skill_data.skill_name}! [{self.skill_data.telegraph_danger} DANGER]")

    def update(self, boss: 'SoulslikeBoss', delta_time: float) -> str:
        self.elapsed += delta_time
        if self.elapsed >= self.duration:
            return self.next_state_name
        return self.name

    def exit(self, boss: 'SoulslikeBoss') -> None:
        boss.current_telegraph = None


class GenericHit(ActionState):
    """Generic hit/execution state"""

    def __init__(self, skill_data: SkillData, next_state_name: str):
        super().__init__(f"Hit[{skill_data.skill_name}]")
        self.skill_data = skill_data
        self.next_state_name = next_state_name
        self.elapsed = 0
        self.hit_dealt = False

    def enter(self, boss: 'SoulslikeBoss') -> None:
        self.elapsed = 0
        self.hit_dealt = False
        if self.skill_data.damage_multiplier > 0:
            print(f"    [X] {boss.name} - {self.skill_data.skill_name}!")

    def update(self, boss: 'SoulslikeBoss', delta_time: float) -> str:
        if not self.hit_dealt and boss.target and self.skill_data.damage_multiplier > 0:
            self.hit_dealt = True
            import math
            dx = boss.target.position[0] - boss.position[0]
            dy = boss.target.position[1] - boss.position[1]
            distance = math.sqrt(dx**2 + dy**2)

            if distance <= boss.attack_range:
                # Use new damage calculation system
                from src.combat.damage_calculator import DamageCalculator, Element

                # Get element from skill
                skill_element = Element.PHYSICAL  # Default
                if self.skill_data.element.lower() in ['fire', 'ice', 'lightning', 'dark', 'physical']:
                    skill_element = Element(self.skill_data.element.lower())

                # Calculate damage
                damage = DamageCalculator.calculate_boss_to_player_damage(
                    boss=boss,
                    player=boss.target,
                    skill_multiplier=self.skill_data.damage_multiplier,
                    skill_element=skill_element
                )

                boss.target.take_damage(damage, can_parry=self.skill_data.can_parry)
            else:
                print(f"    [MISS] Attack missed! Distance: {distance:.0f} > {boss.attack_range:.0f}")

        self.elapsed += delta_time
        if self.elapsed >= self.skill_data.execution_time:
            return self.next_state_name
        return self.name

    def exit(self, boss: 'SoulslikeBoss') -> None:
        pass


class GenericGap(ActionState):
    """Generic gap state (mini opening)"""

    def __init__(self, skill_data: SkillData, next_state_name: str, announce: SkillData = None,
                 announce_danger: str = "MEDIUM"):
        super().__init__(f"Gap[{skill_data.skill_name}]")
        self.skill_data = skill_data
        self.next_state_name = next_state_name
        self.elapsed = 0
        # Combo follow-up: warn about the hit that comes right after this gap
        self.announce = announce
        self.announce_danger = announce_danger

    def enter(self, boss: 'SoulslikeBoss') -> None:
        self.elapsed = 0
        boss.is_vulnerable = self.skill_data.makes_vulnerable
        if self.announce:
            boss.current_telegraph = self.announce_danger
            boss.current_attack_parryable = self.announce.can_parry
            boss.next_hit_at = (getattr(boss, 'elapsed_time', 0.0) + self.skill_data.execution_time
                                + getattr(boss, 'last_delta_time', 0.0))
        if self.skill_data.makes_vulnerable:
            print(f"    [GAP] Brief gap! [{self.skill_data.execution_time:.2f}s window]")

    def update(self, boss: 'SoulslikeBoss', delta_time: float) -> str:
        self.elapsed += delta_time
        if self.elapsed >= self.skill_data.execution_time:
            return self.next_state_name
        return self.name

    def exit(self, boss: 'SoulslikeBoss') -> None:
        boss.is_vulnerable = False
        if self.announce:
            boss.current_telegraph = None


class GenericRecovery(ActionState):
    """Generic recovery state (big opening)"""

    def __init__(self, skill_data: SkillData):
        super().__init__(f"Recovery[{skill_data.skill_name}]")
        self.skill_data = skill_data
        self.elapsed = 0

    def enter(self, boss: 'SoulslikeBoss') -> None:
        self.elapsed = 0
        boss.velocity = [0, 0]
        boss.is_vulnerable = self.skill_data.is_punishable

        if self.skill_data.is_punishable:
            print(f"    [OPENING] {boss.name} is recovering! [ATTACK WINDOW: {self.duration:.1f}s]")

    @property
    def duration(self) -> float:
        # Attack skills store their recovery in recovery_time; standalone
        # 'recovery' combo steps store it in execution_time (recovery_time is 0).
        if self.skill_data.skill_type == 'recovery':
            return self.skill_data.execution_time
        return self.skill_data.recovery_time

    def update(self, boss: 'SoulslikeBoss', delta_time: float) -> str:
        self.elapsed += delta_time
        if self.elapsed >= self.duration:
            return "COMPLETE"
        return self.name

    def exit(self, boss: 'SoulslikeBoss') -> None:
        boss.is_vulnerable = False


# ==================== FSM Factory Functions ====================

def create_attack_fsm(skill_id: str) -> ActionFSM:
    """Create FSM for a single attack skill"""
    db = get_skill_db()
    skill = db.get_skill(skill_id)

    if not skill:
        raise ValueError(f"Skill not found: {skill_id}")

    if skill.skill_type not in ['attack', 'instant']:
        raise ValueError(f"Skill {skill_id} is not an attack (type: {skill.skill_type})")

    fsm = ActionFSM(skill.skill_name)

    # Instant attacks (no telegraph)
    if skill.skill_type == "instant" or skill.telegraph_duration == 0:
        fsm.add_state(GenericHit(skill, f"Recovery[{skill.skill_name}]"), is_initial=True)
    else:
        # Normal attacks with telegraph
        fsm.add_state(GenericTelegraph(skill, f"Hit[{skill.skill_name}]"), is_initial=True)
        fsm.add_state(GenericHit(skill, f"Recovery[{skill.skill_name}]"))

    # Add recovery if needed
    if skill.recovery_time > 0:
        fsm.add_state(GenericRecovery(skill))

    return fsm


def create_combo_fsm(group_id: str) -> ActionFSM:
    """Create FSM for a combo group"""
    db = get_skill_db()
    group = db.get_group(group_id)

    if not group:
        raise ValueError(f"Group not found: {group_id}")

    if group.group_type != 'combo':
        raise ValueError(f"Group {group_id} is not a combo (type: {group.group_type})")

    fsm = ActionFSM(group.group_name)

    # Resolve steps up front so every state knows the exact name of the next one.
    # Names look like "Step_1[Medium Hit]" (unique + readable in the visualizer).
    steps = []
    for i, skill_id in enumerate(group.skill_sequence):
        skill = db.get_skill(skill_id)
        if not skill:
            raise ValueError(f"Combo {group_id}: unknown skill '{skill_id}' at step {i}")
        steps.append((f"Step_{i}[{skill.skill_name}]", skill))
    if not steps:
        raise ValueError(f"Combo {group_id} has no steps")
    first_step = steps[0][0]
    # A combo counts as parryable only if every damaging step can be parried
    combo_parryable = all(s.can_parry for _, s in steps if s.skill_type in ('hit', 'attack', 'instant'))
    lead_in = 0.0  # time spent in non-damaging steps before the first hit
    for _, s in steps:
        if s.skill_type in ('hit', 'attack', 'instant'):
            break
        lead_in += s.execution_time

    # Add initial telegraph
    if group.telegraph_duration > 0:
        class ComboTelegraph(ActionState):
            def __init__(self, grp: SkillGroup):
                super().__init__(f"Telegraph[{grp.group_name}]")
                self.group = grp
                self.elapsed = 0

            def enter(self, boss):
                self.elapsed = 0
                self.duration = self.group.telegraph_duration * getattr(boss, 'telegraph_mult', 1.0)
                boss.velocity = [0, 0]
                boss.current_telegraph = self.group.telegraph_danger
                boss.current_attack_parryable = combo_parryable
                # First damaging step lands after the telegraph plus any leading gaps (e.g. feints)
                boss.next_hit_at = (getattr(boss, 'elapsed_time', 0.0) + self.duration + lead_in
                                    + getattr(boss, 'last_delta_time', 0.0))
                print(f"    [!] {boss.name} telegraphs {self.group.group_name}!")

            def update(self, boss, delta_time):
                self.elapsed += delta_time
                if self.elapsed >= self.duration:
                    return first_step
                return self.name

            def exit(self, boss):
                boss.current_telegraph = None

        fsm.add_state(ComboTelegraph(group), is_initial=True)

    # Add all steps: telegraph -> Step_0 -> Step_1 -> ... -> COMPLETE
    for i, (state_name, skill) in enumerate(steps):
        skill_id = skill.skill_id
        next_state = steps[i + 1][0] if i + 1 < len(steps) else "COMPLETE"

        if skill.skill_type in ('hit', 'attack', 'instant'):
            state = GenericHit(skill, next_state)
        elif skill.skill_type == 'gap':
            # A gap between hits announces the next hit (the combo telegraph already
            # covers gaps before the first hit, e.g. a feint's pause)
            nxt = steps[i + 1][1] if i + 1 < len(steps) else None
            seen_hit = any(s.skill_type in ('hit', 'attack', 'instant') for _, s in steps[:i])
            announce = nxt if (seen_hit and nxt and nxt.skill_type in ('hit', 'attack', 'instant')) else None
            danger = group.telegraph_danger if group.telegraph_danger not in ('', 'NONE') else 'MEDIUM'
            state = GenericGap(skill, next_state, announce=announce, announce_danger=danger)
        elif skill.skill_type == 'recovery':
            if i + 1 != len(steps):
                raise ValueError(f"Combo {group_id}: recovery '{skill_id}' must be the last step")
            state = GenericRecovery(skill)
        else:
            raise ValueError(f"Combo {group_id}: unsupported skill type '{skill.skill_type}' ({skill_id})")

        state.name = state_name
        fsm.add_state(state, is_initial=(i == 0 and group.telegraph_duration <= 0))

    return fsm


# ==================== Factory Function Generators ====================

def make_attack_factory(skill_id: str) -> Callable[[], ActionFSM]:
    """Create a factory function for an attack (for use in BT nodes)"""
    def factory():
        return create_attack_fsm(skill_id)
    return factory


def make_combo_factory(group_id: str) -> Callable[[], ActionFSM]:
    """Create a factory function for a combo (for use in BT nodes)"""
    def factory():
        return create_combo_fsm(group_id)
    return factory


if __name__ == "__main__":
    # Test
    print("Testing Improved Skill FSM Factory V2\n")

    # Test attack skill
    print("Creating Heavy Slam FSM...")
    slam_fsm = create_attack_fsm("heavy_slam")
    print(f"  FSM Name: {slam_fsm.name}")
    print(f"  States: {len(slam_fsm.states)}")
    print(f"  State Names: {list(slam_fsm.states.keys())}")

    # Test instant skill
    print("\nCreating Shadow Strike FSM (instant)...")
    shadow_fsm = create_attack_fsm("shadow_strike")
    print(f"  FSM Name: {shadow_fsm.name}")
    print(f"  States: {len(shadow_fsm.states)}")
    print(f"  State Names: {list(shadow_fsm.states.keys())}")

    # Test combo
    print("\nCreating 3-Hit Combo FSM...")
    combo_fsm = create_combo_fsm("three_hit_combo")
    print(f"  FSM Name: {combo_fsm.name}")
    print(f"  States: {len(combo_fsm.states)}")
    print(f"  State Names: {list(combo_fsm.states.keys())}")

    print("\nFactory functions created successfully!")
