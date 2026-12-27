"""
Damage Calculation System
모듈화된 피해량 계산 공식
"""

from enum import Enum
from typing import Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from src.entities.player_controller import Player
    from src.entities.soulslike_boss import SoulslikeBoss


class Element(Enum):
    """5가지 속성"""
    PHYSICAL = "physical"  # 물리
    FIRE = "fire"          # 화염
    ICE = "ice"            # 냉기
    LIGHTNING = "lightning"  # 번개
    DARK = "dark"          # 암흑


class DamageFormula:
    """
    피해량 계산 공식 모듈
    수정이 용이하도록 각 단계를 메서드로 분리
    """

    @staticmethod
    def calculate_defense_rate(defense: float) -> float:
        """
        방어율 계산

        공식: 방어율 = 1 - 방어력 / (100 + 방어력)

        예시:
        - 방어력 0 -> 방어율 1.0 (100% 피해)
        - 방어력 50 -> 방어율 0.67 (67% 피해)
        - 방어력 100 -> 방어율 0.5 (50% 피해)
        - 방어력 200 -> 방어율 0.33 (33% 피해)
        """
        if defense < 0:
            defense = 0
        return 1.0 - (defense / (100.0 + defense))

    @staticmethod
    def calculate_elemental_damage(
        element_attack: float,
        element_resistance: float
    ) -> float:
        """
        속성 피해 계산

        공식: 속성 공격력 * (1 - 속성 내성)

        Args:
            element_attack: 공격자의 속성 공격력
            element_resistance: 방어자의 속성 내성 (0.0 ~ 1.0)

        Returns:
            속성 피해량
        """
        if element_resistance < 0:
            element_resistance = 0
        if element_resistance > 1.0:
            element_resistance = 1.0

        return element_attack * (1.0 - element_resistance)

    @staticmethod
    def calculate_total_damage(
        base_attack: float,
        skill_multiplier: float,
        defense_rate: float,
        elemental_damage: float = 0.0
    ) -> float:
        """
        최종 피해량 계산

        공식: (공격력 + 속성 피해) * 스킬 배율 * 방어율

        Args:
            base_attack: 기본 공격력
            skill_multiplier: 스킬 대미지 배율
            defense_rate: 방어율 (0.0 ~ 1.0)
            elemental_damage: 속성 피해량

        Returns:
            최종 피해량
        """
        raw_damage = (base_attack + elemental_damage) * skill_multiplier
        final_damage = raw_damage * defense_rate
        return max(1.0, final_damage)  # 최소 1 피해

    @classmethod
    def calculate_damage(
        cls,
        attacker_attack: float,
        defender_defense: float,
        skill_multiplier: float,
        skill_element: Optional[Element] = None,
        attacker_element_attacks: dict = None,
        defender_element_resistances: dict = None
    ) -> float:
        """
        통합 피해량 계산 함수

        Args:
            attacker_attack: 공격자 공격력
            defender_defense: 방어자 방어력
            skill_multiplier: 스킬 대미지 배율
            skill_element: 스킬의 속성 (없으면 None)
            attacker_element_attacks: 공격자 속성 공격력 dict
            defender_element_resistances: 방어자 속성 내성 dict

        Returns:
            최종 피해량
        """
        # 1. 방어율 계산
        defense_rate = cls.calculate_defense_rate(defender_defense)

        # 2. 속성 피해 계산 (스킬에 속성이 있는 경우)
        elemental_damage = 0.0
        if skill_element and attacker_element_attacks and defender_element_resistances:
            element_name = skill_element.value
            element_attack = attacker_element_attacks.get(element_name, 0.0)
            element_resistance = defender_element_resistances.get(element_name, 0.0)
            elemental_damage = cls.calculate_elemental_damage(element_attack, element_resistance)

        # 3. 최종 피해량 계산
        final_damage = cls.calculate_total_damage(
            attacker_attack,
            skill_multiplier,
            defense_rate,
            elemental_damage
        )

        return final_damage


def get_element_from_string(element_str: str) -> Optional[Element]:
    """문자열을 Element enum으로 변환"""
    if not element_str or element_str.lower() == "none":
        return None

    try:
        return Element[element_str.upper()]
    except KeyError:
        return None


class DamageCalculator:
    """
    피해량 계산기 - 편의 클래스
    엔티티 간 피해 계산을 쉽게 수행
    """

    @staticmethod
    def calculate_player_to_boss_damage(
        player,
        boss,
        skill_multiplier: float,
        skill_element: Optional[Element] = None
    ) -> float:
        """플레이어가 보스에게 입히는 피해"""
        return DamageFormula.calculate_damage(
            attacker_attack=player.attack_damage,
            defender_defense=boss.defense,
            skill_multiplier=skill_multiplier,
            skill_element=skill_element,
            attacker_element_attacks=player.element_attacks,
            defender_element_resistances=boss.element_resistances
        )

    @staticmethod
    def calculate_boss_to_player_damage(
        boss,
        player,
        skill_multiplier: float,
        skill_element: Optional[Element] = None
    ) -> float:
        """보스가 플레이어에게 입히는 피해"""
        return DamageFormula.calculate_damage(
            attacker_attack=boss.attack_damage,
            defender_defense=player.defense,
            skill_multiplier=skill_multiplier,
            skill_element=skill_element,
            attacker_element_attacks=boss.element_attacks,
            defender_element_resistances=player.element_resistances
        )


if __name__ == "__main__":
    print("=" * 70)
    print("피해량 계산 공식 테스트")
    print("=" * 70)

    # 테스트 1: 방어율 계산
    print("\n[테스트 1] 방어율 계산")
    for defense in [0, 25, 50, 100, 150, 200]:
        defense_rate = DamageFormula.calculate_defense_rate(defense)
        print(f"  방어력 {defense:3d} -> 방어율 {defense_rate:.3f} ({defense_rate*100:.1f}% 피해)")

    # 테스트 2: 속성 피해
    print("\n[테스트 2] 속성 피해 계산")
    element_attack = 50
    for resistance in [0.0, 0.2, 0.5, 0.8, 1.0]:
        elem_dmg = DamageFormula.calculate_elemental_damage(element_attack, resistance)
        print(f"  속성 공격 50, 내성 {resistance:.1f} -> 속성 피해 {elem_dmg:.1f}")

    # 테스트 3: 전체 피해 계산
    print("\n[테스트 3] 전체 피해 계산")
    print("  기본 공격력: 100")
    print("  스킬 배율: 1.5x")
    print("  방어력: 50 (방어율 0.67)")

    damage = DamageFormula.calculate_damage(
        attacker_attack=100,
        defender_defense=50,
        skill_multiplier=1.5
    )
    print(f"  속성 없음 -> 피해: {damage:.1f}")

    damage_with_element = DamageFormula.calculate_damage(
        attacker_attack=100,
        defender_defense=50,
        skill_multiplier=1.5,
        skill_element=Element.FIRE,
        attacker_element_attacks={"fire": 30},
        defender_element_resistances={"fire": 0.2}
    )
    print(f"  화염 속성 (공격 30, 내성 0.2) -> 피해: {damage_with_element:.1f}")

    # 테스트 4: 다양한 시나리오
    print("\n[테스트 4] 다양한 시나리오")
    scenarios = [
        ("약한 적", 50, 0, 1.0, None),
        ("일반 적", 100, 50, 1.2, None),
        ("강한 적", 150, 100, 1.5, None),
        ("화염 취약", 100, 50, 1.0, Element.FIRE),
        ("얼음 저항", 100, 50, 1.0, Element.ICE),
    ]

    attacker_elements = {
        "fire": 40,
        "ice": 30,
        "lightning": 35,
        "dark": 25,
        "physical": 0
    }

    defender_elements = {
        "fire": 0.1,  # 화염 취약 (10% 저항)
        "ice": 0.6,   # 얼음 강함 (60% 저항)
        "lightning": 0.3,
        "dark": 0.4,
        "physical": 0.0
    }

    for name, atk, def_, mult, elem in scenarios:
        dmg = DamageFormula.calculate_damage(
            attacker_attack=atk,
            defender_defense=def_,
            skill_multiplier=mult,
            skill_element=elem,
            attacker_element_attacks=attacker_elements if elem else None,
            defender_element_resistances=defender_elements if elem else None
        )
        elem_str = f" [{elem.value}]" if elem else ""
        print(f"  {name:12s}{elem_str:12s} -> 피해: {dmg:6.1f}")

    print("\n" + "=" * 70)
    print("피해량 계산 공식 테스트 완료!")
    print("=" * 70)
