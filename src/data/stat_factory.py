"""
Stat Factory - Complete builder for Players and Bosses from CSV
Combines stat loading with skill preset loading
"""

from typing import Tuple, Optional
from src.entities.player_controller import Player
from src.entities.soulslike_boss import SoulslikeBoss
from src.data.stat_loader import get_stat_db
from src.utils.data_driven_builders_v2 import get_boss_tree
from src.data.equipment_loader import get_equipment_db


def create_player(
    position: Tuple[float, float],
    character_id: str = "default_hunter",
    weapon_id: Optional[str] = None,
    armor_group_id: Optional[str] = None,
    verbose: bool = True
) -> Player:
    """
    Create a player from CSV data with optional equipment

    Args:
        position: Starting position (x, y)
        character_id: ID from character_stats.csv
        weapon_id: Optional weapon ID to equip
        armor_group_id: Optional armor group ID to equip (full set)
        verbose: Print equipment messages

    Returns:
        Player instance with stats from CSV and equipped gear

    Example:
        >>> player = create_player((0, 0), "aggressive_warrior", "warrior_sword_flame", "warrior_set")
        >>> print(player.name)  # "Warrior"
        >>> print(player.attack_damage)  # Base 65.0 + weapon bonus
    """
    player = Player(position, character_id)

    # Equip gear if provided
    if weapon_id or armor_group_id:
        eq_db = get_equipment_db()

        if weapon_id:
            weapon = eq_db.get_item(weapon_id)
            if weapon:
                player.equip_item(weapon, verbose=verbose)

        if armor_group_id:
            armor_pieces = eq_db.get_armor_pieces_for_group(armor_group_id)
            if armor_pieces:
                player.equip_armor_group(armor_pieces, verbose=verbose)

    return player


def create_boss(position: Tuple[float, float], monster_id: str = "cursed_knight") -> SoulslikeBoss:
    """
    Create a boss from CSV data
    Automatically loads stats and builds behavior tree from skill preset

    Args:
        position: Starting position (x, y)
        monster_id: ID from monster_stats.csv

    Returns:
        SoulslikeBoss instance with stats and behavior from CSV

    Example:
        >>> boss = create_boss((0, 150), "fire_dragon")
        >>> print(boss.name)  # "Fire Dragon"
        >>> print(boss.max_health)  # 1500.0
    """
    # Load monster stats to get skill preset
    db = get_stat_db()
    stats = db.get_monster(monster_id)

    if not stats:
        raise ValueError(f"Monster not found: {monster_id}")

    # Build behavior tree from skill preset using unified function
    # get_boss_tree handles all presets including fire_dragon, ice_titan, etc.
    tree = get_boss_tree(stats.skill_preset)

    # Create boss with stats and tree
    boss = SoulslikeBoss(position, tree, monster_id)

    return boss


def list_available_characters():
    """List all available character types"""
    db = get_stat_db()
    chars = db.list_characters()

    print("\n" + "=" * 70)
    print("AVAILABLE CHARACTERS")
    print("=" * 70)

    for char_id in chars:
        char = db.get_character(char_id)
        print(f"\n  {char.character_name} ({char_id})")
        print(f"    Class: {char.class_type}")
        print(f"    HP: {char.max_health:.0f} | Stamina: {char.max_stamina:.0f} (Regen: {char.stamina_regen:.0f}/s)")
        print(f"    Attack: {char.attack_damage:.0f} dmg | Speed: {char.move_speed:.0f}")
        print(f"    Dodge: {char.dodge_duration:.1f}s (iframe: {char.iframe_duration:.1f}s, cost: {char.dodge_stamina_cost:.0f})")
        print(f"    Parry: Window {char.parry_window:.2f}s (cost: {char.parry_stamina_cost:.0f})")
        print(f"    {char.description}")

    print("\n" + "=" * 70)


def list_available_monsters():
    """List all available monster types"""
    db = get_stat_db()
    monsters = db.list_monsters()

    print("\n" + "=" * 70)
    print("AVAILABLE MONSTERS")
    print("=" * 70)

    for monster_id in monsters:
        monster = db.get_monster(monster_id)
        print(f"\n  {monster.monster_name} ({monster_id})")
        print(f"    Type: {monster.monster_type}")
        print(f"    HP: {monster.max_health:.0f} | Attack: {monster.attack_damage:.0f}")
        print(f"    Speed: {monster.move_speed:.0f} | Range: {monster.attack_range:.0f}")
        print(f"    Preset: {monster.skill_preset}")
        print(f"    Phase 2: {monster.phase2_hp_threshold * 100:.0f}% HP -> Speed x{monster.phase2_speed_mult}, Damage x{monster.phase2_damage_mult}")
        print(f"    Phase 3: {monster.phase3_hp_threshold * 100:.0f}% HP -> Speed x{monster.phase3_speed_mult}, Damage x{monster.phase3_damage_mult}")
        print(f"    {monster.description}")

    print("\n" + "=" * 70)


def create_balanced_match(player_pos: Tuple[float, float] = (0, 0), boss_pos: Tuple[float, float] = (0, 150)):
    """
    Create a balanced player vs boss matchup for testing

    Returns:
        tuple: (Player, SoulslikeBoss)
    """
    player = create_player(player_pos, "default_hunter")
    boss = create_boss(boss_pos, "cursed_knight")
    return player, boss


def create_custom_match(
    player_pos: Tuple[float, float],
    boss_pos: Tuple[float, float],
    character_id: str,
    monster_id: str
):
    """
    Create a custom player vs boss matchup

    Args:
        player_pos: Player starting position
        boss_pos: Boss starting position
        character_id: Character type from character_stats.csv
        monster_id: Monster type from monster_stats.csv

    Returns:
        tuple: (Player, SoulslikeBoss)

    Example:
        >>> player, boss = create_custom_match((0, 0), (0, 150), "nimble_rogue", "fire_dragon")
    """
    player = create_player(player_pos, character_id)
    boss = create_boss(boss_pos, monster_id)
    return player, boss


if __name__ == "__main__":
    print("Testing Stat Factory\n")

    # List available options
    list_available_characters()
    list_available_monsters()

    # Test creating player
    print("\n" + "=" * 70)
    print("TESTING PLAYER CREATION")
    print("=" * 70)

    hunter = create_player((0, 0), "default_hunter")
    print(f"\nCreated: {hunter.name}")
    print(f"  Class: {hunter.class_type}")
    print(f"  HP: {hunter.max_health}")
    print(f"  Attack: {hunter.attack_damage}")
    print(f"  Dodge i-frames: {hunter.iframe_duration}s")

    warrior = create_player((0, 0), "aggressive_warrior")
    print(f"\nCreated: {warrior.name}")
    print(f"  Class: {warrior.class_type}")
    print(f"  HP: {warrior.max_health}")
    print(f"  Attack: {warrior.attack_damage}")
    print(f"  Dodge i-frames: {warrior.iframe_duration}s")

    # Test creating boss
    print("\n" + "=" * 70)
    print("TESTING BOSS CREATION")
    print("=" * 70)

    knight = create_boss((0, 150), "cursed_knight")
    print(f"\nCreated: {knight.name}")
    print(f"  Type: {knight.monster_type}")
    print(f"  HP: {knight.max_health}")
    print(f"  Attack: {knight.attack_damage}")
    print(f"  Phase 2 at: {knight.phase2_hp_threshold * 100}% HP")

    dragon = create_boss((0, 150), "fire_dragon")
    print(f"\nCreated: {dragon.name}")
    print(f"  Type: {dragon.monster_type}")
    print(f"  HP: {dragon.max_health}")
    print(f"  Attack: {dragon.attack_damage}")
    print(f"  Phase 2 at: {dragon.phase2_hp_threshold * 100}% HP")

    # Test matchup creation
    print("\n" + "=" * 70)
    print("TESTING MATCHUP CREATION")
    print("=" * 70)

    player, boss = create_balanced_match()
    print(f"\nBalanced Match:")
    print(f"  Player: {player.name} (HP: {player.max_health})")
    print(f"  Boss: {boss.name} (HP: {boss.max_health})")

    player2, boss2 = create_custom_match((0, 0), (0, 150), "nimble_rogue", "shadow_demon")
    print(f"\nCustom Match:")
    print(f"  Player: {player2.name} (HP: {player2.max_health}, Speed: {player2.move_speed})")
    print(f"  Boss: {boss2.name} (HP: {boss2.max_health}, Speed: {boss2.move_speed})")

    print("\n" + "=" * 70)
    print("Stat factory working correctly!")
    print("=" * 70)
