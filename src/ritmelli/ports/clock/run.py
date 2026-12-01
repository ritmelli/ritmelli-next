from datetime import UTC, datetime
from threading import Timer

from ritmelli.kernel import Emit, runs
from ritmelli.ports.clock.effects import Wait, Waited


@runs(Wait, rail="general")
def wait(effect: Wait, emit: Emit, /) -> None:
    def fire() -> None:
        emit(Waited(effect, datetime.now(UTC).isoformat(timespec="seconds")))

    timer = Timer(effect.seconds, fire)
    timer.daemon = True
    timer.start()
