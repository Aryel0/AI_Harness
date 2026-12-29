from enum import Enum

from src.errors import LifecycleError


class LifecycleState(str, Enum):
    INIT = "INIT"
    RUNNING = "RUNNING"
    STOPPED = "STOPPED"
    ERROR = "ERROR"


TRANSITIONS: dict[LifecycleState, list[LifecycleState]] = {
    LifecycleState.INIT: [LifecycleState.RUNNING],
    LifecycleState.RUNNING: [LifecycleState.STOPPED, LifecycleState.ERROR],
    LifecycleState.STOPPED: [LifecycleState.RUNNING],
    LifecycleState.ERROR: [],
}


class Lifecycle:
    def __init__(self) -> None:
        self.state = LifecycleState.INIT

    def transition(self, to: LifecycleState) -> None:
        if not isinstance(to, LifecycleState) or to not in TRANSITIONS[self.state]:
            raise LifecycleError(
                f"Cannot transition from {self.state} to {to}"
            )

        self.state = to