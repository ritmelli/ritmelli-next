import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.lap_test import Fake
from ritmelli.audio.lap_voice_test import Bench
from ritmelli.audio.messages import ByApp, Preset, PresetTaken
from ritmelli.audio.ring import Chain


class Doubled:
    def __init__(self) -> None:
        self.closed = 0

    def process(self, block: NDArray[np.float32]) -> bool:
        block *= 2
        return True

    def close(self) -> None:
        self.closed += 1


def spoken(bench: Bench, *laps: float) -> None:
    bench.inbox.append(Preset(1, b"fx", b"app"))
    bench.lap.run(laps[0])
    bench.device.voices.append(np.full(480, 0.25, np.float32))
    for now in laps[1:]:
        bench.lap.run(now)


@pytest.mark.parametrize(
    ("made", "by_app", "heard"),
    [
        (Doubled(), "chain", 0.5),
        ("missing", "missing", 0.25),
        ("refused 1", "none", 0.25),
    ],
)
def test_with_no_ring_the_preset_is_answered_at_once_and_the_voice_is_heard(
    made: Chain | str, by_app: ByApp, heard: float
) -> None:
    bench = Bench(None)
    bench.chains[b"app"] = made
    spoken(bench, 0.0, 0.01)
    assert list(bench.events) == [PresetTaken(1, -1, by_app)]
    levels = (bench.levels.now["mic"], bench.levels.now["out"])
    assert (bench.heard(), levels) == ([heard], (heard, 0.0))


def test_a_later_ring_gets_the_kept_preset_and_a_new_preset_closes_the_chain() -> None:
    ring, empty, first = Fake(), Fake(), Doubled()
    kept, dropped = Bench(None, ring), Bench(None, empty)
    kept.chains |= {b"app": first, b"next": Doubled()}
    for bench in (kept, dropped):
        spoken(bench, 0.0, 0.5, 1.0, 1.5)
    kept.inbox.append(Preset(2, b"next fx", b"next"))
    kept.lap.run(2.0)
    kept.lap.run(2.5)
    written = [[c for c in each.calls if c[0] == "preset"] for each in (ring, empty)]
    assert written == [[("preset", b"fx"), ("preset", b"next fx")], [("preset", b"")]]
    assert first.closed == 1


def test_with_the_ring_the_filter_runs_the_effect_and_the_app_runs_no_chain() -> None:
    ring = Fake()
    bench = Bench(ring)
    bench.chains[b"app"] = Doubled()
    spoken(bench, 0.0, 0.01)
    ring.answer = (2, 0)
    bench.lap.run(0.02)
    assert (bench.heard(), list(bench.events)) == ([0.25], [PresetTaken(1, 0, "none")])
