"""
CSV Utilities - Helper functions for loading and parsing CSV files
"""

import csv
import os
from typing import Dict, List, Callable, TypeVar, Optional

T = TypeVar('T')


def load_csv_to_dict(
    file_path: str,
    key_field: str,
    row_parser: Callable[[Dict[str, str]], T],
    verbose: bool = True
) -> Dict[str, T]:
    """
    Generic CSV loader that converts rows to objects and indexes by key

    Args:
        file_path: Path to CSV file
        key_field: Field name to use as dictionary key
        row_parser: Function that converts a row dict to desired object
        verbose: Print loading message

    Returns:
        Dictionary mapping key_field values to parsed objects

    Example:
        >>> def parse_item(row):
        ...     return Item(row['id'], row['name'], float(row['price']))
        >>> items = load_csv_to_dict('items.csv', 'id', parse_item)
    """
    result = {}

    if not os.path.exists(file_path):
        if verbose:
            print(f"Warning: {file_path} not found")
        return result

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)

            for row in reader:
                try:
                    key = row[key_field]
                    obj = row_parser(row)
                    result[key] = obj
                except (KeyError, ValueError) as e:
                    if verbose:
                        print(f"Warning: Failed to parse row in {file_path}: {e}")
                    continue

        if verbose:
            print(f"Loaded {len(result)} entries from {file_path}")

    except Exception as e:
        if verbose:
            print(f"Error loading {file_path}: {e}")

    return result


def load_csv_to_list(
    file_path: str,
    row_parser: Callable[[Dict[str, str]], T],
    verbose: bool = True
) -> List[T]:
    """
    Generic CSV loader that converts rows to objects in a list

    Args:
        file_path: Path to CSV file
        row_parser: Function that converts a row dict to desired object
        verbose: Print loading message

    Returns:
        List of parsed objects
    """
    result = []

    if not os.path.exists(file_path):
        if verbose:
            print(f"Warning: {file_path} not found")
        return result

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)

            for row in reader:
                try:
                    obj = row_parser(row)
                    result.append(obj)
                except (KeyError, ValueError) as e:
                    if verbose:
                        print(f"Warning: Failed to parse row in {file_path}: {e}")
                    continue

        if verbose:
            print(f"Loaded {len(result)} entries from {file_path}")

    except Exception as e:
        if verbose:
            print(f"Error loading {file_path}: {e}")

    return result


def safe_float(value: str, default: float = 0.0) -> float:
    """
    Safely convert string to float with default

    Args:
        value: String value to convert
        default: Default value if conversion fails

    Returns:
        Converted float or default
    """
    try:
        return float(value)
    except (ValueError, TypeError):
        return default


def safe_int(value: str, default: int = 0) -> int:
    """
    Safely convert string to int with default

    Args:
        value: String value to convert
        default: Default value if conversion fails

    Returns:
        Converted int or default
    """
    try:
        return int(value)
    except (ValueError, TypeError):
        return default


def safe_bool(value: str, default: bool = False) -> bool:
    """
    Safely convert string to bool

    Args:
        value: String value to convert ('true', 'yes', '1' = True)
        default: Default value if conversion fails

    Returns:
        Converted bool or default
    """
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.lower() in ('true', 'yes', '1', 'on')
    return default


if __name__ == "__main__":
    print("=" * 70)
    print("CSV Utils Test")
    print("=" * 70)

    # Test safe converters
    print("\nTest 1: Safe converters")
    print(f"  safe_float('123.45'): {safe_float('123.45')}")
    print(f"  safe_float('invalid', 99.9): {safe_float('invalid', 99.9)}")
    print(f"  safe_int('42'): {safe_int('42')}")
    print(f"  safe_int('bad', -1): {safe_int('bad', -1)}")
    print(f"  safe_bool('true'): {safe_bool('true')}")
    print(f"  safe_bool('false'): {safe_bool('false')}")
    print(f"  safe_bool('invalid', True): {safe_bool('invalid', True)}")

    print("\n" + "=" * 70)
    print("CSV Utils ready!")
