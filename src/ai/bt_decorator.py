"""
Decorator Nodes - Nodes that modify behavior of a single child
"""

from typing import TYPE_CHECKING
from src.ai.bt_node import BTNode, NodeStatus

if TYPE_CHECKING:
    from bt_monster import BTMonster


class Decorator(BTNode):
    """Base class for decorator nodes (modifies one child)"""

    def __init__(self, name: str, child: BTNode = None):
        super().__init__(name)
        self.child = child

    def set_child(self, child: BTNode) -> None:
        """Set the child node"""
        self.child = child

    def reset(self):
        """Reset this node and child"""
        super().reset()
        if self.child:
            self.child.reset()


class Inverter(Decorator):
    """
    Inverts the result of its child.
    SUCCESS -> FAILURE
    FAILURE -> SUCCESS
    RUNNING -> RUNNING
    """

    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        if not self.child:
            self.status = NodeStatus.FAILURE
            return NodeStatus.FAILURE

        status = self.child.tick(monster, delta_time)

        if status == NodeStatus.SUCCESS:
            self.status = NodeStatus.FAILURE
            return NodeStatus.FAILURE
        elif status == NodeStatus.FAILURE:
            self.status = NodeStatus.SUCCESS
            return NodeStatus.SUCCESS
        else:  # RUNNING
            self.status = NodeStatus.RUNNING
            return NodeStatus.RUNNING


class AlwaysRunning(Decorator):
    """
    Always returns RUNNING - never completes!
    Useful for root nodes that should run forever.
    """

    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        if not self.child:
            self.status = NodeStatus.RUNNING
            return NodeStatus.RUNNING

        # Tick child but ignore its result
        self.child.tick(monster, delta_time)

        # Always return RUNNING
        self.status = NodeStatus.RUNNING
        return NodeStatus.RUNNING


class Repeater(Decorator):
    """
    Repeats its child a specified number of times or infinitely.
    Returns SUCCESS after all repetitions complete.
    """

    def __init__(self, name: str, child: BTNode = None, repeat_count: int = -1):
        super().__init__(name, child)
        self.repeat_count = repeat_count  # -1 means infinite
        self.current_count = 0

    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        if not self.child:
            self.status = NodeStatus.FAILURE
            return NodeStatus.FAILURE

        while True:
            status = self.child.tick(monster, delta_time)

            if status == NodeStatus.RUNNING:
                self.status = NodeStatus.RUNNING
                return NodeStatus.RUNNING

            # Child finished (success or failure)
            self.current_count += 1
            self.child.reset()

            # Check if we've repeated enough times
            if self.repeat_count > 0 and self.current_count >= self.repeat_count:
                self.current_count = 0
                self.status = NodeStatus.SUCCESS
                return NodeStatus.SUCCESS

            # Infinite repeat or still have more repeats
            if self.repeat_count == -1:
                # For infinite repeats, return running to avoid infinite loop
                self.status = NodeStatus.RUNNING
                return NodeStatus.RUNNING

    def reset(self):
        super().reset()
        self.current_count = 0


class RepeatUntilFail(Decorator):
    """
    Repeats its child until it fails.
    Always returns RUNNING (unless child fails, then returns SUCCESS).
    """

    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        if not self.child:
            self.status = NodeStatus.FAILURE
            return NodeStatus.FAILURE

        status = self.child.tick(monster, delta_time)

        if status == NodeStatus.FAILURE:
            self.reset()
            self.status = NodeStatus.SUCCESS
            return NodeStatus.SUCCESS

        # Keep running
        if status == NodeStatus.SUCCESS:
            self.child.reset()

        self.status = NodeStatus.RUNNING
        return NodeStatus.RUNNING


class Succeeder(Decorator):
    """
    Always returns SUCCESS regardless of child result.
    Useful for tasks where failure should be ignored.
    """

    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        if self.child:
            self.child.tick(monster, delta_time)

        self.status = NodeStatus.SUCCESS
        return NodeStatus.SUCCESS


class UntilSuccess(Decorator):
    """
    Repeats child until it succeeds.
    Returns RUNNING while child fails or is running.
    Returns SUCCESS when child succeeds.
    """

    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        if not self.child:
            self.status = NodeStatus.FAILURE
            return NodeStatus.FAILURE

        status = self.child.tick(monster, delta_time)

        if status == NodeStatus.SUCCESS:
            self.reset()
            self.status = NodeStatus.SUCCESS
            return NodeStatus.SUCCESS

        # Keep trying
        if status == NodeStatus.FAILURE:
            self.child.reset()

        self.status = NodeStatus.RUNNING
        return NodeStatus.RUNNING


class Cooldown(Decorator):
    """
    Prevents child from executing until cooldown expires.
    Returns FAILURE during cooldown, otherwise executes child.

    If the monster keeps a running clock (monster.elapsed_time), the cooldown is
    measured in game time, so it keeps counting down while other branches of the
    tree are running. Otherwise it falls back to counting only its own ticks.
    """

    def __init__(self, name: str, child: BTNode = None, cooldown_time: float = 1.0):
        super().__init__(name, child)
        self.cooldown_time = cooldown_time
        self.time_since_last = cooldown_time  # Start ready
        self.last_used_at = None  # Game time of last success (clock mode)

    def tick(self, monster: 'BTMonster', delta_time: float) -> NodeStatus:
        now = getattr(monster, 'elapsed_time', None)
        if now is not None:
            self.time_since_last = (self.cooldown_time if self.last_used_at is None
                                    else now - self.last_used_at)
        else:
            self.time_since_last += delta_time

        if self.time_since_last < self.cooldown_time:
            # if 'Slam' in self.name:
            #     print(f"  [Cooldown] {self.name}: {self.time_since_last:.1f}/{self.cooldown_time:.1f} - COOLING DOWN")
            self.status = NodeStatus.FAILURE
            return NodeStatus.FAILURE

        if not self.child:
            self.status = NodeStatus.FAILURE
            return NodeStatus.FAILURE

        status = self.child.tick(monster, delta_time)

        # Reset cooldown on success
        if status == NodeStatus.SUCCESS:
            self.time_since_last = 0
            self.last_used_at = now

        self.status = status
        return status

    def reset(self):
        super().reset()
        # Don't reset timer on node reset
