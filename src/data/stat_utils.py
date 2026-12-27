"""
Stat Utilities - Helper functions for stat calculations and parsing
"""

from typing import Optional, Tuple


def parse_stat_bonus(bonus: str) -> Optional[Tuple[str, float, bool]]:
    """
    Parse a stat bonus string like "defense+20" or "max_hp+10%"

    Args:
        bonus: Bonus string to parse

    Returns:
        Tuple of (stat_name, value, is_percentage) or None if invalid

    Examples:
        >>> parse_stat_bonus("defense+20")
        ("defense", 20.0, False)
        >>> parse_stat_bonus("max_hp+10%")
        ("max_hp", 0.1, True)
        >>> parse_stat_bonus("invalid")
        None
    """
    if not bonus or bonus == "none":
        return None

    try:
        if '+' in bonus:
            stat, value_str = bonus.split('+')
            stat = stat.strip()
            value_str = value_str.strip()

            # Check for percentage
            is_percent = value_str.endswith('%')
            if is_percent:
                value = float(value_str[:-1]) / 100.0
            else:
                value = float(value_str)

            return (stat, value, is_percent)
    except (ValueError, IndexError):
        pass

    return None


def apply_stat_multiplier(base_value: float, multiplier: float, is_additive: bool = True) -> float:
    """
    Apply a stat multiplier to a base value

    Args:
        base_value: The base stat value
        multiplier: The multiplier to apply
        is_additive: If True, adds (e.g., value * (1 + mult)), otherwise multiplies directly

    Returns:
        Modified value

    Examples:
        >>> apply_stat_multiplier(100, 0.2, is_additive=True)
        120.0
        >>> apply_stat_multiplier(100, 1.5, is_additive=False)
        150.0
    """
    if is_additive:
        return base_value * (1.0 + multiplier)
    else:
        return base_value * multiplier


def clamp_value(value: float, min_val: float = 0.0, max_val: float = float('inf')) -> float:
    """
    Clamp a value between min and max

    Args:
        value: Value to clamp
        min_val: Minimum value
        max_val: Maximum value

    Returns:
        Clamped value
    """
    return max(min_val, min(value, max_val))


class StatModifier:
    """
    Helper class for applying stat modifications
    """

    @staticmethod
    def apply_bonus_to_entity(entity, bonus: str) -> bool:
        """
        Apply a stat bonus to an entity

        Args:
            entity: Entity object with stats
            bonus: Bonus string to apply

        Returns:
            True if successfully applied, False otherwise
        """
        parsed = parse_stat_bonus(bonus)
        if not parsed:
            return False

        stat, value, is_percent = parsed

        # Apply bonus based on stat type
        if stat == 'defense':
            if is_percent:
                entity.defense *= (1 + value)
            else:
                entity.defense += value
            return True

        elif stat == 'max_hp':
            old_max_hp = entity.max_health
            if is_percent:
                entity.max_health *= (1 + value)
            else:
                entity.max_health += value
            # Scale current health proportionally
            if old_max_hp > 0:
                health_pct = entity.health / old_max_hp
                entity.health = entity.max_health * health_pct
            return True

        elif stat == 'attack':
            if is_percent:
                entity.attack_damage *= (1 + value)
            else:
                entity.attack_damage += value
            return True

        elif stat == 'stamina_regen' and hasattr(entity, 'stamina_regen'):
            entity.stamina_regen += value
            return True

        elif stat == 'move_speed':
            if is_percent:
                entity.move_speed *= (1 + value)
            else:
                entity.move_speed += value
            return True

        elif stat == 'max_stamina' and hasattr(entity, 'max_stamina'):
            old_max_stamina = entity.max_stamina
            if is_percent:
                entity.max_stamina *= (1 + value)
            else:
                entity.max_stamina += value
            # Scale current stamina proportionally
            if old_max_stamina > 0:
                stamina_pct = entity.stamina / old_max_stamina
                entity.stamina = entity.max_stamina * stamina_pct
            return True

        return False


if __name__ == "__main__":
    # Test parsing
    print("=" * 70)
    print("Stat Utils Test")
    print("=" * 70)

    print("\nTest 1: Parse stat bonuses")
    test_bonuses = [
        "defense+20",
        "max_hp+10%",
        "attack+15",
        "stamina_regen+5",
        "move_speed+10%",
        "invalid",
        "none"
    ]

    for bonus in test_bonuses:
        result = parse_stat_bonus(bonus)
        print(f"  {bonus:20s} -> {result}")

    print("\nTest 2: Apply multipliers")
    print(f"  Base 100, +20% additive: {apply_stat_multiplier(100, 0.2, True)}")
    print(f"  Base 100, ×1.5 direct: {apply_stat_multiplier(100, 1.5, False)}")

    print("\nTest 3: Clamp values")
    print(f"  Clamp 150 (0-100): {clamp_value(150, 0, 100)}")
    print(f"  Clamp -10 (0-100): {clamp_value(-10, 0, 100)}")
    print(f"  Clamp 50 (0-100): {clamp_value(50, 0, 100)}")

    print("\n" + "=" * 70)
    print("All tests completed!")
