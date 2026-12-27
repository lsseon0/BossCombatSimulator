"""
Stat Data Loader with Element System
Loads character and monster stats from CSV files including defense and element stats
"""

from dataclasses import dataclass
from typing import Dict, Optional
import os
from src.data.csv_utils import load_csv_to_dict, safe_float
from src.data.resource_path import get_data_dir


@dataclass
class CharacterStats:
    """Character stats from CSV with defense and element system"""
    character_id: str
    character_name: str
    class_type: str

    # Health and Stamina
    max_health: float
    max_stamina: float
    stamina_regen: float

    # Movement
    move_speed: float
    dodge_speed: float

    # Dodge Mechanics
    dodge_duration: float
    dodge_stamina_cost: float
    dodge_cooldown: float
    iframe_duration: float

    # Parry Mechanics
    parry_duration: float
    parry_window: float
    parry_stamina_cost: float
    parry_cooldown: float

    # Attack Mechanics
    attack_damage: float
    attack_duration: float
    attack_stamina_cost: float
    attack_cooldown: float

    # Defense
    defense: float

    # Element Attacks
    fire_attack: float
    ice_attack: float
    lightning_attack: float
    dark_attack: float
    physical_attack: float

    # Element Resistances (0.0 ~ 1.0)
    fire_resistance: float
    ice_resistance: float
    lightning_resistance: float
    dark_resistance: float
    physical_resistance: float

    description: str


@dataclass
class MonsterStats:
    """Monster stats from CSV with defense and element system"""
    monster_id: str
    monster_name: str
    monster_type: str

    # Basic Stats
    max_health: float
    attack_damage: float
    move_speed: float
    detection_range: float
    attack_range: float

    # Phase 2 Multipliers
    phase2_hp_threshold: float
    phase2_speed_mult: float
    phase2_damage_mult: float

    # Phase 3 Multipliers
    phase3_hp_threshold: float
    phase3_speed_mult: float
    phase3_damage_mult: float

    # Defense
    defense: float

    # Element Attacks
    fire_attack: float
    ice_attack: float
    lightning_attack: float
    dark_attack: float
    physical_attack: float

    # Element Resistances (0.0 ~ 1.0)
    fire_resistance: float
    ice_resistance: float
    lightning_resistance: float
    dark_resistance: float
    physical_resistance: float

    # Skill Preset
    skill_preset: str
    description: str

    # Phase 3: telegraph durations are multiplied by this (< 1.0 = shorter warnings)
    phase3_telegraph_mult: float = 0.75


class StatDatabase:
    """Centralized database for all stat data"""

    def __init__(self, data_dir: str = None):
        self.data_dir = data_dir if data_dir is not None else get_data_dir()
        self.characters: Dict[str, CharacterStats] = {}
        self.monsters: Dict[str, MonsterStats] = {}
        self._load_all()

    def _load_all(self):
        """Load all stat data"""
        self._load_characters()
        self._load_monsters()

    def _load_characters(self):
        """Load character stats from CSV using utility function"""
        file_path = os.path.join(self.data_dir, "character_stats.csv")

        def parse_character(row: dict) -> CharacterStats:
            return CharacterStats(
                character_id=row['character_id'],
                character_name=row['character_name'],
                class_type=row['class_type'],
                max_health=safe_float(row['max_health']),
                max_stamina=safe_float(row['max_stamina']),
                stamina_regen=safe_float(row['stamina_regen']),
                move_speed=safe_float(row['move_speed']),
                dodge_speed=safe_float(row['dodge_speed']),
                dodge_duration=safe_float(row['dodge_duration']),
                dodge_stamina_cost=safe_float(row['dodge_stamina_cost']),
                dodge_cooldown=safe_float(row['dodge_cooldown']),
                iframe_duration=safe_float(row['iframe_duration']),
                parry_duration=safe_float(row['parry_duration']),
                parry_window=safe_float(row['parry_window']),
                parry_stamina_cost=safe_float(row['parry_stamina_cost']),
                parry_cooldown=safe_float(row['parry_cooldown']),
                attack_damage=safe_float(row['attack_damage']),
                attack_duration=safe_float(row['attack_duration']),
                attack_stamina_cost=safe_float(row['attack_stamina_cost']),
                attack_cooldown=safe_float(row['attack_cooldown']),
                defense=safe_float(row['defense']),
                fire_attack=safe_float(row['fire_attack']),
                ice_attack=safe_float(row['ice_attack']),
                lightning_attack=safe_float(row['lightning_attack']),
                dark_attack=safe_float(row['dark_attack']),
                physical_attack=safe_float(row['physical_attack']),
                fire_resistance=safe_float(row['fire_resistance']),
                ice_resistance=safe_float(row['ice_resistance']),
                lightning_resistance=safe_float(row['lightning_resistance']),
                dark_resistance=safe_float(row['dark_resistance']),
                physical_resistance=safe_float(row['physical_resistance']),
                description=row.get('description', '')
            )

        self.characters = load_csv_to_dict(file_path, 'character_id', parse_character)

    def _load_monsters(self):
        """Load monster stats from CSV using utility function"""
        file_path = os.path.join(self.data_dir, "monster_stats.csv")

        def parse_monster(row: dict) -> MonsterStats:
            return MonsterStats(
                monster_id=row['monster_id'],
                monster_name=row['monster_name'],
                monster_type=row['monster_type'],
                max_health=safe_float(row['max_health']),
                attack_damage=safe_float(row['attack_damage']),
                move_speed=safe_float(row['move_speed']),
                detection_range=safe_float(row['detection_range']),
                attack_range=safe_float(row['attack_range']),
                phase2_hp_threshold=safe_float(row['phase2_hp_threshold']),
                phase2_speed_mult=safe_float(row['phase2_speed_mult']),
                phase2_damage_mult=safe_float(row['phase2_damage_mult']),
                phase3_hp_threshold=safe_float(row['phase3_hp_threshold']),
                phase3_speed_mult=safe_float(row['phase3_speed_mult']),
                phase3_damage_mult=safe_float(row['phase3_damage_mult']),
                phase3_telegraph_mult=safe_float(row.get('phase3_telegraph_mult'), 0.75),
                defense=safe_float(row['defense']),
                fire_attack=safe_float(row['fire_attack']),
                ice_attack=safe_float(row['ice_attack']),
                lightning_attack=safe_float(row['lightning_attack']),
                dark_attack=safe_float(row['dark_attack']),
                physical_attack=safe_float(row['physical_attack']),
                fire_resistance=safe_float(row['fire_resistance']),
                ice_resistance=safe_float(row['ice_resistance']),
                lightning_resistance=safe_float(row['lightning_resistance']),
                dark_resistance=safe_float(row['dark_resistance']),
                physical_resistance=safe_float(row['physical_resistance']),
                skill_preset=row.get('skill_preset', 'balanced'),
                description=row.get('description', '')
            )

        self.monsters = load_csv_to_dict(file_path, 'monster_id', parse_monster)

    # Query methods
    def get_character(self, character_id: str) -> Optional[CharacterStats]:
        """Get character stats by ID"""
        return self.characters.get(character_id)

    def get_monster(self, monster_id: str) -> Optional[MonsterStats]:
        """Get monster stats by ID"""
        return self.monsters.get(monster_id)

    def list_characters(self) -> list:
        """List all character IDs"""
        return list(self.characters.keys())

    def list_monsters(self) -> list:
        """List all monster IDs"""
        return list(self.monsters.keys())

    def get_characters_by_type(self, class_type: str) -> list:
        """Get all characters of a specific class type"""
        return [c for c in self.characters.values() if c.class_type == class_type]

    def get_monsters_by_type(self, monster_type: str) -> list:
        """Get all monsters of a specific type"""
        return [m for m in self.monsters.values() if m.monster_type == monster_type]


# Singleton instance
_stat_db = None


def get_stat_db() -> StatDatabase:
    """Get singleton stat database instance"""
    global _stat_db
    if _stat_db is None:
        _stat_db = StatDatabase()
    return _stat_db


if __name__ == "__main__":
    print("Testing Stat Data Loader with Element System\n")
    print("=" * 70)

    # Load database
    db = get_stat_db()

    # Test character with elements
    print("\nTesting Character Element Stats:")
    print("-" * 70)
    hunter = db.get_character("default_hunter")
    if hunter:
        print(f"\n{hunter.character_name}:")
        print(f"  Defense: {hunter.defense}")
        print(f"  Element Attacks: Fire {hunter.fire_attack}, Ice {hunter.ice_attack}, Lightning {hunter.lightning_attack}, Dark {hunter.dark_attack}, Physical {hunter.physical_attack}")
        print(f"  Element Resistances: Fire {hunter.fire_resistance}, Ice {hunter.ice_resistance}, Lightning {hunter.lightning_resistance}, Dark {hunter.dark_resistance}, Physical {hunter.physical_resistance}")

    warrior = db.get_character("aggressive_warrior")
    if warrior:
        print(f"\n{warrior.character_name} (Fire Affinity):")
        print(f"  Defense: {warrior.defense}")
        print(f"  Element Attacks: Fire {warrior.fire_attack}, Ice {warrior.ice_attack}, Lightning {warrior.lightning_attack}, Dark {warrior.dark_attack}, Physical {warrior.physical_attack}")
        print(f"  Element Resistances: Fire {warrior.fire_resistance}, Ice {warrior.ice_resistance}, Lightning {warrior.lightning_resistance}, Dark {warrior.dark_resistance}, Physical {warrior.physical_resistance}")

    # Test monster with elements
    print("\n\nTesting Monster Element Stats:")
    print("-" * 70)
    dragon = db.get_monster("fire_dragon")
    if dragon:
        print(f"\n{dragon.monster_name}:")
        print(f"  Defense: {dragon.defense}")
        print(f"  Element Attacks: Fire {dragon.fire_attack}, Ice {dragon.ice_attack}, Lightning {dragon.lightning_attack}, Dark {dragon.dark_attack}, Physical {dragon.physical_attack}")
        print(f"  Element Resistances: Fire {dragon.fire_resistance}, Ice {dragon.ice_resistance}, Lightning {dragon.lightning_resistance}, Dark {dragon.dark_resistance}, Physical {dragon.physical_resistance}")

    golem = db.get_monster("ancient_golem")
    if golem:
        print(f"\n{golem.monster_name}:")
        print(f"  Defense: {golem.defense}")
        print(f"  Element Attacks: Fire {golem.fire_attack}, Ice {golem.ice_attack}, Lightning {golem.lightning_attack}, Dark {golem.dark_attack}, Physical {golem.physical_attack}")
        print(f"  Element Resistances: Fire {golem.fire_resistance}, Ice {golem.ice_resistance}, Lightning {golem.lightning_resistance}, Dark {golem.dark_resistance}, Physical {golem.physical_resistance}")

    print("\n" + "=" * 70)
    print("Stat loader with element system working correctly!")
