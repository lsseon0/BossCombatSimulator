"""
Improved Data-Driven Behavior Tree Builders V2
Uses unified skill table and skill groups
"""

from src.ai.bt_composite import Selector, Sequence, RandomSelector
from src.ai.bt_decorator import Cooldown, AlwaysRunning
from src.ai.bt_leafs import HasTarget, CheckDistance, CheckPhase, MoveToTarget
from src.ai.hybrid_bt_nodes import ExecuteFSMAction
from src.data.skill_fsm_factory_v2 import make_attack_factory, make_combo_factory
from src.data.skill_data_loader_v2 import get_skill_db


def build_boss_from_preset(preset_id: str):
    """
    Build boss tree from a preset
    Preset can contain both individual skills and combos
    """
    db = get_skill_db()
    preset = db.get_group(preset_id)

    if not preset or preset.group_type != 'preset':
        raise ValueError(f"Preset not found or invalid: {preset_id}")

    # Expand preset
    expanded = db.expand_preset(preset_id)

    return build_boss_from_skill_list(
        expanded['skills'],
        expanded['combos']
    )


def _phase_gate(min_phase: int) -> list:
    """Leading condition nodes that lock an attack until the boss reaches min_phase"""
    if min_phase and min_phase > 1:
        return [CheckPhase(f"Phase>={min_phase}?", min_phase=min_phase)]
    return []


def build_boss_from_skill_list(skill_ids: list, combo_ids: list = None):
    """
    Build boss tree from lists of skill and combo IDs
    Most flexible method - allows custom combinations
    """
    db = get_skill_db()
    combo_ids = combo_ids or []

    attacks = []

    # Add combos first (higher priority)
    for combo_id in combo_ids:
        combo = db.get_group(combo_id)
        if combo and combo.group_type == 'combo':
            if combo.cooldown > 0:
                attacks.append(
                    Sequence(combo.group_name, _phase_gate(combo.min_phase) + [
                        HasTarget("Target?"),
                        CheckDistance("Range?", distance=115, closer=True),
                        Cooldown(f"{combo.group_name} CD",
                            child=ExecuteFSMAction(combo.group_name, make_combo_factory(combo_id)),
                            cooldown_time=combo.cooldown
                        )
                    ])
                )
            else:
                # No cooldown combo
                attacks.append(
                    Sequence(combo.group_name, _phase_gate(combo.min_phase) + [
                        HasTarget("Target?"),
                        CheckDistance("Range?", distance=115, closer=True),
                        ExecuteFSMAction(combo.group_name, make_combo_factory(combo_id))
                    ])
                )
        else:
            print(f"[BossTree] WARNING: combo '{combo_id}' not found in skill_groups.csv - skipped")

    # Add skills
    for skill_id in skill_ids:
        skill = db.get_skill(skill_id)
        if skill and skill.skill_type in ['attack', 'instant']:
            if skill.cooldown > 0:
                attacks.append(
                    Sequence(skill.skill_name, _phase_gate(skill.min_phase) + [
                        HasTarget("Target?"),
                        CheckDistance("Range?", distance=115, closer=True),
                        Cooldown(f"{skill.skill_name} CD",
                            child=ExecuteFSMAction(skill.skill_name, make_attack_factory(skill_id)),
                            cooldown_time=skill.cooldown
                        )
                    ])
                )
            else:
                # No cooldown - instant pressure attack
                attacks.append(
                    Sequence(skill.skill_name, _phase_gate(skill.min_phase) + [
                        HasTarget("Target?"),
                        CheckDistance("Range?", distance=115, closer=True),
                        ExecuteFSMAction(skill.skill_name, make_attack_factory(skill_id))
                    ])
                )
        else:
            print(f"[BossTree] WARNING: attack skill '{skill_id}' not found in skills_v2.csv - skipped")

    # Attacks with a cooldown form a random pool (pick any ready attack), so
    # bosses mix their patterns instead of always repeating the first ones.
    # Cooldown-free attacks (e.g. Basic Swipe) are only used when nothing in
    # the pool is ready, then the boss approaches.
    pool = [a for a in attacks if any(isinstance(c, Cooldown) for c in a.children)]
    fillers = [a for a in attacks if a not in pool]

    root_children = []
    if pool:
        root_children.append(RandomSelector("Attack Pool", pool))
    root_children.extend(fillers)
    root_children.append(
        Sequence("Approach", [
            HasTarget("Target?"),
            MoveToTarget("Approach", speed_multiplier=1.0)
        ])
    )

    return AlwaysRunning("Forever", child=Selector("Root", root_children))


def build_boss_from_preset_name(name: str):
    """Build boss using preset name - convenience function"""
    preset_map = {
        "fire_dragon": "fire_dragon_set",
        "ice_titan": "ice_titan_set",
        "shadow_assassin": "shadow_assassin_set",
        "heavy_knight": "heavy_knight_set",
        "berserker": "berserker_set"
    }

    preset_id = preset_map.get(name.lower(), name + "_set")
    return build_boss_from_preset(preset_id)


def build_custom_balanced_boss():
    """Custom balanced boss with good mix"""
    skills = [
        "grab_attack",      # unlocked in phase 2 (min_phase in skills_v2.csv)
        "aoe_explosion",    # unlocked in phase 2
        "heavy_slam",
        "quick_swipe",
        "lethal_thrust",
        "spin_attack",
        "dash_strike",
        "basic_swipe"
    ]
    combos = ["three_hit_combo", "double_smash"]
    return build_boss_from_skill_list(skills, combos)


# Easy access functions for each preset
def build_fire_dragon_boss():
    """Fire-themed boss"""
    return build_boss_from_preset("fire_dragon_set")


def build_ice_titan_boss():
    """Ice-themed boss"""
    return build_boss_from_preset("ice_titan_set")


def build_shadow_assassin_boss():
    """Speed and stealth boss"""
    return build_boss_from_preset("shadow_assassin_set")


def build_heavy_knight_boss():
    """Heavy armor boss"""
    return build_boss_from_preset("heavy_knight_set")


def build_berserker_boss():
    """Aggressive berserker boss"""
    return build_boss_from_preset("berserker_set")


# Boss presets dictionary
BOSS_PRESETS = {
    "balanced": build_custom_balanced_boss,
    "fire_dragon": build_fire_dragon_boss,
    "ice_titan": build_ice_titan_boss,
    "shadow_assassin": build_shadow_assassin_boss,
    "heavy_knight": build_heavy_knight_boss,
    "berserker": build_berserker_boss
}


def get_boss_tree(preset: str = "balanced"):
    """
    Get boss tree by preset name.

    Accepts the short names in BOSS_PRESETS ("fire_dragon") as well as the
    preset group IDs used in monster_stats.csv ("fire_dragon_set").
    """
    key = (preset or "balanced").strip().lower()

    builder = BOSS_PRESETS.get(key)
    if builder:
        return builder()

    db = get_skill_db()
    group = db.get_group(key)
    if group and group.group_type == 'preset':
        return build_boss_from_preset(key)

    print(f"[BossTree] WARNING: unknown skill preset '{preset}' - falling back to 'balanced'")
    return build_custom_balanced_boss()


def list_available_presets():
    """List all available boss presets"""
    db = get_skill_db()
    presets = db.get_presets()

    print("\n" + "="*70)
    print("AVAILABLE BOSS PRESETS")
    print("="*70)

    for preset in presets:
        expanded = db.expand_preset(preset.group_id)
        print(f"\n{preset.group_name} ({preset.group_id})")
        print(f"  Description: {preset.description}")
        print(f"  Skills ({len(expanded['skills'])}): {', '.join(expanded['skills'][:5])}")
        if len(expanded['skills']) > 5:
            print(f"    ...and {len(expanded['skills']) - 5} more")
        print(f"  Combos ({len(expanded['combos'])}): {', '.join(expanded['combos'])}")

    print("\n" + "="*70)


if __name__ == "__main__":
    print("Testing Improved Data-Driven Builders V2\n")

    # List available presets
    list_available_presets()

    # Test building from preset
    print("\nBuilding Fire Dragon boss from preset...")
    tree = build_fire_dragon_boss()
    print(f"  Tree: {tree.name}")
    print(f"  Root children: {len(tree.child.children)}")

    # Test custom build
    print("\nBuilding custom boss...")
    custom_tree = build_boss_from_skill_list(
        skill_ids=["heavy_slam", "quick_swipe"],
        combo_ids=["three_hit_combo"]
    )
    print(f"  Tree: {custom_tree.name}")
    print(f"  Root children: {len(custom_tree.child.children)}")

    print("\nAll builders working correctly!")
