"""
Improved Data-Driven Skill System V2
- Single unified skill table
- Separate group table for combos and presets
- Better reusability
"""

import csv
import os
from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class SkillData:
    """Single skill data (can be attack, hit, gap, or recovery)"""
    skill_id: str
    skill_name: str
    skill_type: str  # attack, hit, gap, recovery, instant
    telegraph_duration: float
    telegraph_danger: str  # LOW, MEDIUM, HIGH, LETHAL, NONE
    execution_time: float
    damage_multiplier: float  # Changed from damage to multiplier
    element: str  # physical, fire, ice, lightning, dark, none
    can_parry: bool
    recovery_time: float
    is_punishable: bool  # Creates opening for player attack
    makes_vulnerable: bool  # Used for gaps - makes boss vulnerable
    cooldown: float
    description: str
    min_phase: int = 1  # Boss phase (1-3) from which the BT may use this skill


@dataclass
class SkillGroup:
    """Group of skills (combo or preset)"""
    group_id: str
    group_name: str
    group_type: str  # combo, preset
    telegraph_skill: Optional[str]  # Optional custom telegraph
    telegraph_duration: float
    telegraph_danger: str
    cooldown: float
    description: str
    skill_sequence: List[str]  # List of skill_ids
    min_phase: int = 1  # Combos only: boss phase from which it is used


class SkillDatabase:
    """Manages all skill data"""

    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.skills: Dict[str, SkillData] = {}
        self.groups: Dict[str, SkillGroup] = {}

    def load_all(self):
        """Load all data"""
        self.load_skills()
        self.load_groups()

    def load_skills(self, filename: str = "skills_v2.csv"):
        """Load all skills from CSV"""
        filepath = os.path.join(self.data_dir, filename)

        if not os.path.exists(filepath):
            print(f"[SkillDB] Warning: {filepath} not found")
            return

        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                skill = SkillData(
                    skill_id=row['skill_id'],
                    skill_name=row['skill_name'],
                    skill_type=row['skill_type'],
                    telegraph_duration=float(row['telegraph_duration']),
                    telegraph_danger=row['telegraph_danger'],
                    execution_time=float(row['execution_time']),
                    damage_multiplier=float(row['damage_multiplier']),
                    element=row['element'],
                    can_parry=row['can_parry'].lower() == 'true',
                    recovery_time=float(row['recovery_time']),
                    is_punishable=row['is_punishable'].lower() == 'true',
                    makes_vulnerable=row['makes_vulnerable'].lower() == 'true',
                    cooldown=float(row['cooldown']),
                    description=row['description'],
                    min_phase=int(float(row.get('min_phase') or 1))
                )
                self.skills[skill.skill_id] = skill

        print(f"[SkillDB] Loaded {len(self.skills)} skills from {filename}")

    def load_groups(self, filename: str = "skill_groups.csv"):
        """Load skill groups from CSV"""
        filepath = os.path.join(self.data_dir, filename)

        if not os.path.exists(filepath):
            print(f"[SkillDB] Warning: {filepath} not found")
            return

        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Parse skill sequence
                skill_ids = [s.strip() for s in row['skill_sequence'].split('|')]

                group = SkillGroup(
                    group_id=row['group_id'],
                    group_name=row['group_name'],
                    group_type=row['group_type'],
                    telegraph_skill=row['telegraph_skill'] if row['telegraph_skill'] else None,
                    telegraph_duration=float(row['telegraph_duration']) if row['telegraph_duration'] else 0.0,
                    telegraph_danger=row['telegraph_danger'] if row['telegraph_danger'] else 'NONE',
                    cooldown=float(row['cooldown']) if row['cooldown'] else 0.0,
                    description=row['description'],
                    skill_sequence=skill_ids,
                    min_phase=int(float(row.get('min_phase') or 1))
                )
                self.groups[group.group_id] = group

        print(f"[SkillDB] Loaded {len(self.groups)} skill groups from {filename}")

    def get_skill(self, skill_id: str) -> Optional[SkillData]:
        """Get skill by ID"""
        return self.skills.get(skill_id)

    def get_group(self, group_id: str) -> Optional[SkillGroup]:
        """Get group by ID"""
        return self.groups.get(group_id)

    def get_group_skills(self, group_id: str) -> List[SkillData]:
        """Get all skills in a group"""
        group = self.groups.get(group_id)
        if not group:
            return []

        return [self.skills[sid] for sid in group.skill_sequence if sid in self.skills]

    def list_skills(self) -> List[str]:
        """List all skill IDs"""
        return list(self.skills.keys())

    def list_groups(self) -> List[str]:
        """List all group IDs"""
        return list(self.groups.keys())

    def get_skills_by_type(self, skill_type: str) -> List[SkillData]:
        """Get all skills of a specific type"""
        return [s for s in self.skills.values() if s.skill_type == skill_type]

    def get_attack_skills(self) -> List[SkillData]:
        """Get all attack skills (excludes hits, gaps, recovery)"""
        return self.get_skills_by_type('attack') + self.get_skills_by_type('instant')

    def get_combos(self) -> List[SkillGroup]:
        """Get all combo groups"""
        return [g for g in self.groups.values() if g.group_type == 'combo']

    def get_presets(self) -> List[SkillGroup]:
        """Get all preset groups"""
        return [g for g in self.groups.values() if g.group_type == 'preset']

    def expand_preset(self, preset_id: str) -> Dict[str, List[str]]:
        """
        Expand a preset into skills and combos
        Returns: {'skills': [...], 'combos': [...]}
        """
        preset = self.groups.get(preset_id)
        if not preset or preset.group_type != 'preset':
            return {'skills': [], 'combos': []}

        skills = []
        combos = []

        for item_id in preset.skill_sequence:
            if item_id in self.skills:
                skills.append(item_id)
            elif item_id in self.groups:
                combos.append(item_id)

        return {'skills': skills, 'combos': combos}

    def print_summary(self):
        """Print database summary"""
        print("\n" + "="*70)
        print("SKILL DATABASE SUMMARY (V2)")
        print("="*70)
        print(f"Total Skills: {len(self.skills)}")
        print(f"Total Groups: {len(self.groups)}")
        print()

        # Group by type
        types = {}
        for skill in self.skills.values():
            types[skill.skill_type] = types.get(skill.skill_type, 0) + 1
        print("Skills by Type:")
        for stype, count in sorted(types.items()):
            print(f"  {stype}: {count}")
        print()

        # Attack skills only
        attacks = self.get_attack_skills()
        print(f"Attack Skills: {len(attacks)}")
        print()

        # Groups
        combos = self.get_combos()
        presets = self.get_presets()
        print(f"Combos: {len(combos)}")
        for combo in combos:
            print(f"  - {combo.group_name} ({len(combo.skill_sequence)} steps)")
        print()

        print(f"Presets: {len(presets)}")
        for preset in presets:
            expanded = self.expand_preset(preset.group_id)
            print(f"  - {preset.group_name}: {len(expanded['skills'])} skills, {len(expanded['combos'])} combos")
        print("="*70 + "\n")


# Singleton instance
_skill_db = None

def get_skill_db(data_dir: str = None) -> SkillDatabase:
    """Get singleton skill database instance"""
    global _skill_db
    if _skill_db is None:
        if data_dir is None:
            from src.data.resource_path import get_data_dir
            data_dir = get_data_dir()
        _skill_db = SkillDatabase(data_dir)
        _skill_db.load_all()
    return _skill_db


if __name__ == "__main__":
    # Test
    db = SkillDatabase()
    db.load_all()
    db.print_summary()

    # Test skill retrieval
    print("\n" + "="*70)
    print("EXAMPLES")
    print("="*70)

    slam = db.get_skill("heavy_slam")
    if slam:
        print(f"\n[Attack Skill] {slam.skill_name}")
        print(f"  Type: {slam.skill_type}")
        print(f"  Damage Multiplier: {slam.damage_multiplier}x")
        print(f"  Element: {slam.element}")
        print(f"  Telegraph: {slam.telegraph_duration}s ({slam.telegraph_danger})")
        print(f"  Cooldown: {slam.cooldown}s")

    combo = db.get_group("three_hit_combo")
    if combo:
        print(f"\n[Combo] {combo.group_name}")
        print(f"  Type: {combo.group_type}")
        print(f"  Steps: {len(combo.skill_sequence)}")
        print(f"  Sequence: {' -> '.join(combo.skill_sequence)}")
        print(f"  Cooldown: {combo.cooldown}s")

    preset = db.get_group("fire_dragon_set")
    if preset:
        print(f"\n[Preset] {preset.group_name}")
        expanded = db.expand_preset(preset.group_id)
        print(f"  Skills: {', '.join(expanded['skills'])}")
        print(f"  Combos: {', '.join(expanded['combos'])}")
