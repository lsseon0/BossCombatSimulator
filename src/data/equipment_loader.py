"""
Equipment Loader - Load items and armor groups from CSV
"""

import os
from dataclasses import dataclass
from typing import Dict, List, Optional
from src.data.csv_utils import load_csv_to_dict, safe_float
from src.data.resource_path import get_data_dir


@dataclass
class Item:
    """Single item (weapon or armor piece)"""
    item_id: str
    item_name: str
    item_type: str  # "weapon" or "armor"
    slot: str  # "weapon", "helmet", "armor", "pants", "gloves", "boots"
    class_type: str  # Class restriction (or "All")
    armor_group: str  # Which armor set this belongs to (empty for weapons)
    attack_bonus: float
    defense_bonus: float
    stamina_cost_mult: float
    attack_speed_mult: float
    special_effect: str
    description: str


@dataclass
class ArmorGroup:
    """Armor set definition with bonuses"""
    group_id: str
    group_name: str
    armor_type: str  # Heavy, Medium, Light
    class_type: str  # Class restriction (or "All")
    set_bonus_2: str  # 2-piece bonus
    set_bonus_4: str  # 4-piece bonus
    set_bonus_5: str  # 5-piece bonus (full set)
    description: str


@dataclass
class EquippedGear:
    """Player's currently equipped gear"""
    weapon: Optional[Item] = None
    helmet: Optional[Item] = None
    armor: Optional[Item] = None
    pants: Optional[Item] = None
    gloves: Optional[Item] = None
    boots: Optional[Item] = None

    def get_armor_pieces(self) -> List[Item]:
        """Get list of equipped armor pieces"""
        pieces = []
        if self.helmet:
            pieces.append(self.helmet)
        if self.armor:
            pieces.append(self.armor)
        if self.pants:
            pieces.append(self.pants)
        if self.gloves:
            pieces.append(self.gloves)
        if self.boots:
            pieces.append(self.boots)
        return pieces

    def get_armor_group_counts(self) -> Dict[str, int]:
        """Count how many pieces of each armor group are equipped"""
        counts = {}
        for piece in self.get_armor_pieces():
            if piece.armor_group:
                counts[piece.armor_group] = counts.get(piece.armor_group, 0) + 1
        return counts

    def get_total_defense(self) -> float:
        """Get total defense from all equipped gear"""
        total = 0.0
        if self.weapon:
            total += self.weapon.defense_bonus
        for piece in self.get_armor_pieces():
            total += piece.defense_bonus
        return total

    def get_total_attack(self) -> float:
        """Get total attack bonus from all equipped gear"""
        total = 0.0
        if self.weapon:
            total += self.weapon.attack_bonus
        for piece in self.get_armor_pieces():
            total += piece.attack_bonus
        return total


class EquipmentDatabase:
    """Database for all items and armor groups"""

    def __init__(self, data_dir: str = None):
        self.data_dir = data_dir if data_dir is not None else get_data_dir()
        self.items: Dict[str, Item] = {}
        self.armor_groups: Dict[str, ArmorGroup] = {}
        self.items_by_class: Dict[str, List[Item]] = {}
        self.items_by_slot: Dict[str, List[Item]] = {}

        self._load_items()
        self._load_armor_groups()

    def _load_items(self):
        """Load all items from CSV using utility function"""
        file_path = os.path.join(self.data_dir, "items.csv")

        def parse_item(row: dict) -> Item:
            return Item(
                item_id=row['item_id'],
                item_name=row['item_name'],
                item_type=row['item_type'],
                slot=row['slot'],
                class_type=row['class_type'],
                armor_group=row.get('armor_group', ''),
                attack_bonus=safe_float(row['attack_bonus']),
                defense_bonus=safe_float(row['defense_bonus']),
                stamina_cost_mult=safe_float(row['stamina_cost_mult'], 1.0),
                attack_speed_mult=safe_float(row['attack_speed_mult'], 1.0),
                special_effect=row.get('special_effect', ''),
                description=row.get('description', '')
            )

        self.items = load_csv_to_dict(file_path, 'item_id', parse_item)

        # Build secondary indexes
        for item in self.items.values():
            # Group by class
            if item.class_type not in self.items_by_class:
                self.items_by_class[item.class_type] = []
            self.items_by_class[item.class_type].append(item)

            # Also add to "All" if it's available for all classes
            if item.class_type == "All":
                for class_name in ["Hunter", "Warrior", "Knight", "Rogue", "Berserker", "Tank", "Glass Cannon", "Speedster"]:
                    if class_name not in self.items_by_class:
                        self.items_by_class[class_name] = []
                    self.items_by_class[class_name].append(item)

            # Group by slot
            if item.slot not in self.items_by_slot:
                self.items_by_slot[item.slot] = []
            self.items_by_slot[item.slot].append(item)

    def _load_armor_groups(self):
        """Load armor group definitions from CSV using utility function"""
        file_path = os.path.join(self.data_dir, "armor_groups.csv")

        def parse_armor_group(row: dict) -> ArmorGroup:
            return ArmorGroup(
                group_id=row['group_id'],
                group_name=row['group_name'],
                armor_type=row['armor_type'],
                class_type=row['class_type'],
                set_bonus_2=row.get('set_bonus_2', ''),
                set_bonus_4=row.get('set_bonus_4', ''),
                set_bonus_5=row.get('set_bonus_5', ''),
                description=row.get('description', '')
            )

        self.armor_groups = load_csv_to_dict(file_path, 'group_id', parse_armor_group)

    def get_item(self, item_id: str) -> Optional[Item]:
        """Get item by ID"""
        return self.items.get(item_id)

    def get_armor_group(self, group_id: str) -> Optional[ArmorGroup]:
        """Get armor group by ID"""
        return self.armor_groups.get(group_id)

    def get_weapons_for_class(self, class_type: str) -> List[Item]:
        """Get all weapons for a specific class"""
        class_items = self.items_by_class.get(class_type, [])
        return [item for item in class_items if item.item_type == "weapon"]

    def get_armor_pieces_for_group(self, group_id: str) -> List[Item]:
        """Get all armor pieces for a specific group"""
        return [item for item in self.items.values()
                if item.armor_group == group_id]

    def get_armor_groups_for_class(self, class_type: str) -> List[ArmorGroup]:
        """Get all armor groups available for a class"""
        return [group for group in self.armor_groups.values()
                if group.class_type == class_type or group.class_type == "All"]

    def list_items(self):
        """List all item IDs"""
        return list(self.items.keys())

    def list_armor_groups(self):
        """List all armor group IDs"""
        return list(self.armor_groups.keys())


# Singleton instance
_equipment_db = None

def get_equipment_db() -> EquipmentDatabase:
    """Get singleton equipment database"""
    global _equipment_db
    if _equipment_db is None:
        _equipment_db = EquipmentDatabase()
    return _equipment_db


if __name__ == "__main__":
    # Test equipment loader
    print("=" * 80)
    print("EQUIPMENT DATABASE TEST")
    print("=" * 80)

    db = get_equipment_db()

    # Test weapons
    print("\n--- WEAPONS BY CLASS ---")
    for class_type in ["Hunter", "Warrior", "Knight", "Rogue", "Berserker", "Tank", "Glass Cannon", "Speedster"]:
        weapons = db.get_weapons_for_class(class_type)
        if weapons:
            print(f"\n{class_type}:")
            for w in weapons:
                print(f"  {w.item_name} (ATK+{w.attack_bonus}, SPD×{w.attack_speed_mult})")
                print(f"    {w.description}")

    # Test armor groups
    print("\n\n--- ARMOR GROUPS ---")
    for class_type in ["Hunter", "Warrior", "Knight", "Rogue", "Berserker", "Tank", "Glass Cannon", "Speedster"]:
        groups = db.get_armor_groups_for_class(class_type)
        if groups:
            print(f"\n{class_type} Armor Sets:")
            for group in groups:
                pieces = db.get_armor_pieces_for_group(group.group_id)
                total_def = sum(p.defense_bonus for p in pieces)
                print(f"  {group.group_name} ({len(pieces)} pieces, DEF: {total_def:.0f})")
                print(f"    2-Set: {group.set_bonus_2}")
                print(f"    4-Set: {group.set_bonus_4}")
                print(f"    Full: {group.set_bonus_5}")

    print("\n" + "=" * 80)
