"""
Blackboard - Shared data storage for Behavior Tree
"""

from typing import Any, Dict, Optional


class Blackboard:
    """Shared data storage accessible by all nodes in the behavior tree"""

    def __init__(self):
        self.data: Dict[str, Any] = {}

    def set(self, key: str, value: Any) -> None:
        """Store a value in the blackboard"""
        self.data[key] = value

    def get(self, key: str, default: Any = None) -> Any:
        """Retrieve a value from the blackboard"""
        return self.data.get(key, default)

    def has(self, key: str) -> bool:
        """Check if a key exists in the blackboard"""
        return key in self.data

    def remove(self, key: str) -> None:
        """Remove a key from the blackboard"""
        if key in self.data:
            del self.data[key]

    def clear(self) -> None:
        """Clear all data from the blackboard"""
        self.data.clear()

    def __str__(self) -> str:
        return f"Blackboard({len(self.data)} entries)"

    def __repr__(self) -> str:
        return f"Blackboard({self.data})"
