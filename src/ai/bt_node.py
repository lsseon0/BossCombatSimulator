"""
Behavior Tree Node Base Classes
"""

from abc import ABC, abstractmethod
from enum import Enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from bt_monster import BTMonster


class NodeStatus(Enum):
    """Status returned by behavior tree nodes"""
    SUCCESS = "Success"
    FAILURE = "Failure"
    RUNNING = "Running"


class BTNode(ABC):
    """Base class for all behavior tree nodes"""

    def __init__(self, name: str):
        self.name = name
        self.status = NodeStatus.FAILURE

    @abstractmethod
    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        """Execute this node and return its status"""
        pass

    def reset(self):
        """Reset node state"""
        self.status = NodeStatus.FAILURE

    def __str__(self) -> str:
        return f"{self.__class__.__name__}({self.name})"
