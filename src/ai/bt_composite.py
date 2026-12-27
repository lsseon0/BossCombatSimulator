"""
Composite Nodes - Nodes with multiple children
"""

from typing import List, TYPE_CHECKING
from src.ai.bt_node import BTNode, NodeStatus

if TYPE_CHECKING:
    from bt_monster import BTMonster


class Composite(BTNode):
    """Base class for composite nodes (nodes with children)"""

    def __init__(self, name: str, children: List[BTNode] = None):
        super().__init__(name)
        self.children = children or []
        self.current_child_index = 0

    def add_child(self, child: BTNode) -> None:
        """Add a child node"""
        self.children.append(child)

    def reset(self):
        """Reset this node and all children"""
        super().reset()
        self.current_child_index = 0
        for child in self.children:
            child.reset()


class Sequence(Composite):
    """
    Executes children in order until one fails or all succeed.
    Returns SUCCESS if all children succeed.
    Returns FAILURE if any child fails.
    Returns RUNNING if a child is running.
    (AND logic)

    IMPORTANT: Once a child is RUNNING, we commit to it and don't re-evaluate
    previous conditions. This prevents canceling ongoing actions.
    """

    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        # If we're already running a child, continue with that child
        # Don't re-check previous conditions!
        start_index = self.current_child_index

        for i in range(start_index, len(self.children)):
            child = self.children[i]
            status = child.tick(monster, delta_time)

            if status == NodeStatus.RUNNING:
                self.current_child_index = i
                self.status = NodeStatus.RUNNING
                return NodeStatus.RUNNING

            if status == NodeStatus.FAILURE:
                # Only fail if we haven't committed to an action yet
                # If we were running a later child, that's a real failure
                self.reset()
                self.status = NodeStatus.FAILURE
                return NodeStatus.FAILURE

        # All children succeeded
        self.reset()
        self.status = NodeStatus.SUCCESS
        return NodeStatus.SUCCESS


class Selector(Composite):
    """
    Executes children in order until one succeeds or all fail.
    Returns SUCCESS if any child succeeds.
    Returns FAILURE if all children fail.
    Returns RUNNING if a child is running.
    (OR logic / Priority)

    IMPORTANT: Once a child is RUNNING, we commit to it and don't try
    other alternatives. This prevents switching strategies mid-action.
    """

    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        # If we're already running a child, stick with it
        start_index = self.current_child_index

        for i in range(start_index, len(self.children)):
            child = self.children[i]
            status = child.tick(monster, delta_time)

            if status == NodeStatus.RUNNING:
                self.current_child_index = i
                self.status = NodeStatus.RUNNING
                return NodeStatus.RUNNING

            if status == NodeStatus.SUCCESS:
                self.reset()
                self.status = NodeStatus.SUCCESS
                return NodeStatus.SUCCESS

        # All children failed
        self.reset()
        self.status = NodeStatus.FAILURE
        return NodeStatus.FAILURE


class Parallel(Composite):
    """
    Executes all children simultaneously.
    Returns SUCCESS if a specified number of children succeed.
    Returns FAILURE if too many children fail.
    Returns RUNNING if still processing.
    """

    def __init__(self, name: str, children: List[BTNode] = None, success_threshold: int = None):
        super().__init__(name, children)
        # Default: all children must succeed
        self.success_threshold = success_threshold or len(self.children)

    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        success_count = 0
        failure_count = 0
        running_count = 0

        for child in self.children:
            status = child.tick(monster, delta_time)

            if status == NodeStatus.SUCCESS:
                success_count += 1
            elif status == NodeStatus.FAILURE:
                failure_count += 1
            elif status == NodeStatus.RUNNING:
                running_count += 1

        # Check if enough children succeeded
        if success_count >= self.success_threshold:
            self.reset()
            self.status = NodeStatus.SUCCESS
            return NodeStatus.SUCCESS

        # Check if too many failed (impossible to reach threshold)
        if failure_count > len(self.children) - self.success_threshold:
            self.reset()
            self.status = NodeStatus.FAILURE
            return NodeStatus.FAILURE

        # Still running
        self.status = NodeStatus.RUNNING
        return NodeStatus.RUNNING


class RandomSelector(Composite):
    """
    Randomly shuffles children order, then acts like Selector.
    Useful for varied behavior.
    """

    def __init__(self, name: str, children: List[BTNode] = None):
        super().__init__(name, children)
        self.shuffled = False

    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        # Shuffle once per selection (not while a child is running)
        if not self.shuffled:
            import random
            random.shuffle(self.children)
            self.shuffled = True
            self.current_child_index = 0

        # Execute like normal selector; commit to a RUNNING child so other
        # children can't start while it is still executing
        for i in range(self.current_child_index, len(self.children)):
            child = self.children[i]
            status = child.tick(monster, delta_time)

            if status == NodeStatus.RUNNING:
                self.current_child_index = i
                self.status = NodeStatus.RUNNING
                return NodeStatus.RUNNING

            if status == NodeStatus.SUCCESS:
                self.reset()
                self.status = NodeStatus.SUCCESS
                return NodeStatus.SUCCESS

        # All failed
        self.reset()
        self.status = NodeStatus.FAILURE
        return NodeStatus.FAILURE

    def reset(self):
        super().reset()
        self.shuffled = False
