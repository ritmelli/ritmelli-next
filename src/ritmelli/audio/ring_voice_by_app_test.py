import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.lap_test import Fake
from ritmelli.audio.lap_voice_test import Bench
from ritmelli.audio.messages import ByApp, Preset, PresetTaken


class Doubled:
    def __init__(self) -> None:
        self.closed = 0

    def process(self, block: NDArray[np.float32]) -> bool:
        block *= 2
        return True

    def close(self) -> None:
        self.closed += 1


def spoken(bench: Bench, app: bytes, *laps: float) -> None:
    bench.inbox.append(Preset(1, b"fx", app))
    bench.lap.run(laps[0])
    bench.device.voices.append(np.full(480, 0.25, np.float32))
    for now in laps[1:]:
        bench.lap.run(now)


@pytest.mark.parametrize(
    ("app", "by_app", "heard"),
    [
        (b"chain", "chain", 0.5),
        (b"gone", "missing", 0.25),
        (b"refused", "none", 0.25),
        (b"", "none", 0.25),
    ],
)
def test_with_no_ring_the_preset_is_answered_at_once_and_the_voice_is_heard(
    app: bytes, by_app: ByApp, heard: float
) -> None:
    bench = Bench(None)
    bench.chains |= {b"on": Doubled(), b"chain": Doubled(), b"refused": "refused 1"}
    bench.inbox.append(Preset(0, b"on fx", b"on"))
    bench.lap.run(0.0)
    spoken(bench, app, 0.01, 0.02)
    assert list(bench.events)[1:] == [PresetTaken(1, -1, by_app)]
    levels = (bench.levels.now["mic"], bench.levels.now["out"])
    assert (bench.heard(), levels) == ([heard], (heard, 0.0))


def test_a_later_ring_gets_the_kept_preset_and_a_new_preset_closes_the_chain() -> None:
    ring, empty, first = Fake(), Fake(), Doubled()
    empty.answer = (2, 0)
    kept, dropped = Bench(None, ring), Bench(None, empty)
    kept.chains[b"app"] = first
    for bench in (kept, dropped):
        spoken(bench, b"app", 0.0, 0.5, 1.0)
    kept.inbox.append(Preset(2, b"next fx", b"next"))
    kept.lap.run(2.0)
    kept.lap.run(2.5)
    written = [[c for c in each.calls if c[0] == "preset"] for each in (ring, empty)]
    assert written == [[("preset", b"fx"), ("preset", b"next fx")], [("preset", b"")]]
    assert dropped.events[-1] == PresetTaken(1, 0, "none")
    assert first.closed == 1


def test_with_the_ring_the_filter_runs_the_effect_and_the_app_runs_no_chain() -> None:
    ring = Fake()
    bench = Bench(ring)
    bench.chains[b"app"] = Doubled()
    spoken(bench, b"app", 0.0, 0.01)
    ring.answer = (2, 0)
    bench.lap.run(0.02)
    assert (bench.heard(), list(bench.events)) == ([0.25], [PresetTaken(1, 0, "none")])
