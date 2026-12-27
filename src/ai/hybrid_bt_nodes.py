"""
Behavior Tree nodes that wrap FSM actions
"""

from typing import TYPE_CHECKING, Callable
from src.ai.bt_node import BTNode, NodeStatus
from src.entities.hybrid_fsm import ActionFSM

if TYPE_CHECKING:
    from src.entities.hybrid_monster import HybridMonster


class ExecuteFSMAction(BTNode):
    """
    BT node that executes a complete FSM action sequence.
    Returns SUCCESS when FSM completes, FAILURE when FSM fails, RUNNING while executing.
    """

    def __init__(self, name: str, fsm_factory: Callable[[], ActionFSM]):
        super().__init__(name)
        self.fsm_factory = fsm_factory
        self.current_fsm: ActionFSM = None
        self.started = False

    def tick(self, monster: 'HybridMonster', delta_time: float) -> NodeStatus:
        # Start FSM if not started
        if not self.started:
            self.current_fsm = self.fsm_factory()
            self.current_fsm.start(monster)
            self.started = True
            self.status = NodeStatus.RUNNING
            return NodeStatus.RUNNING

        # Update FSM
        still_running = self.current_fsm.update(monster, delta_time)

        if still_running:
            self.status = NodeStatus.RUNNING
            return NodeStatus.RUNNING
        else:
            # FSM finished
            if self.current_fsm.is_complete:
                self.reset()
                self.status = NodeStatus.SUCCESS
                return NodeStatus.SUCCESS
            else:
                self.reset()
                self.status = NodeStatus.FAILURE
                return NodeStatus.FAILURE

    def reset(self):
        super().reset()
        self.started = False
        if self.current_fsm:
            self.current_fsm.reset()
        self.current_fsm = None


class ConditionalFSMAction(BTNode):
    """
    BT node that executes FSM only if condition is met.
    Useful for context-sensitive actions.
    """

    def __init__(
        self,
        name: str,
        fsm_factory: Callable[[], ActionFSM],
        condition: Callable[['HybridMonster'], bool]
    ):
        super().__init__(name)
        self.fsm_factory = fsm_factory
        self.condition = condition
        self.current_fsm: ActionFSM = None
        self.started = False

    def tick(self, monster: 'HybridMonster', delta_time: float) -> NodeStatus:
        # Check condition first
        if not self.started:
            if not self.condition(monster):
                self.status = NodeStatus.FAILURE
                return NodeStatus.FAILURE

            # Condition met, start FSM
            self.current_fsm = self.fsm_factory()
            self.current_fsm.start(monster)
            self.started = True
            self.status = NodeStatus.RUNNING
            return NodeStatus.RUNNING

        # Update FSM
        still_running = self.current_fsm.update(monster, delta_time)

        if still_running:
            self.status = NodeStatus.RUNNING
            return NodeStatus.RUNNING
        else:
            if self.current_fsm.is_complete:
                self.reset()
                self.status = NodeStatus.SUCCESS
                return NodeStatus.SUCCESS
            else:
                self.reset()
                self.status = NodeStatus.FAILURE
                return NodeStatus.FAILURE

    def reset(self):
        super().reset()
        self.started = False
        if self.current_fsm:
            self.current_fsm.reset()
        self.current_fsm = None


class InterruptibleFSMAction(BTNode):
    """
    FSM action that can be interrupted by a condition.
    Useful for cancellable attacks.
    """

    def __init__(
        self,
        name: str,
        fsm_factory: Callable[[], ActionFSM],
        interrupt_condition: Callable[['HybridMonster'], bool]
    ):
        super().__init__(name)
        self.fsm_factory = fsm_factory
        self.interrupt_condition = interrupt_condition
        self.current_fsm: ActionFSM = None
        self.started = False

    def tick(self, monster: 'HybridMonster', delta_time: float) -> NodeStatus:
        # Start FSM if not started
        if not self.started:
            self.current_fsm = self.fsm_factory()
            self.current_fsm.start(monster)
            self.started = True
            self.status = NodeStatus.RUNNING
            return NodeStatus.RUNNING

        # Check for interrupt
        if self.interrupt_condition(monster):
            print(f"  [BT] {self.name} interrupted!")
            self.reset()
            self.status = NodeStatus.FAILURE
            return NodeStatus.FAILURE

        # Update FSM
        still_running = self.current_fsm.update(monster, delta_time)

        if still_running:
            self.status = NodeStatus.RUNNING
            return NodeStatus.RUNNING
        else:
            if self.current_fsm.is_complete:
                self.reset()
                self.status = NodeStatus.SUCCESS
                return NodeStatus.SUCCESS
            else:
                self.reset()
                self.status = NodeStatus.FAILURE
                return NodeStatus.FAILURE

    def reset(self):
        super().reset()
        self.started = False
        if self.current_fsm:
            self.current_fsm.reset()
        self.current_fsm = None
