from ritmelli.kernel import Emit, runs
from ritmelli.ports.clock.effects import Wait

waits: list[Wait] = []


@runs(Wait, rail="general")
def wait(effect: Wait, _emit: Emit, /) -> None:
    waits.append(effect)
