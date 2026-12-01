from datetime import UTC, datetime
from threading import Timer

from ritmelli.kernel import Emit, runs
from ritmelli.ports.clock.effects import Wait, Waited

_lanes: dict[str, Timer] = {}


@runs(Wait, rail="general")
def wait(effect: Wait, emit: Emit, /) -> None:
    def fire() -> None:
        emit(Waited(effect, datetime.now(UTC).isoformat(timespec="seconds")))

    timer = Timer(effect.seconds, fire)
    timer.daemon = True
    if effect.lane is not None:
        if effect.lane in _lanes:
            _lanes[effect.lane].cancel()
        _lanes[effect.lane] = timer
    timer.start()
