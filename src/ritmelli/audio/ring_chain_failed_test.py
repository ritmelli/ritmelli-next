import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.effects import NO_FILTER
from ritmelli.audio.lap_test import Fake
from ritmelli.audio.lap_voice_test import Bench
from ritmelli.audio.messages import ByApp, ChainFailed, Preset, PresetTaken
from ritmelli.audio.ring_voice_by_app_test import Doubled
from ritmelli.audio.ring_voice_refused_test import beats, game


class Broken(Doubled):
    def process(self, block: NDArray[np.float32]) -> bool:
        block.fill(0.0)
        return False


def speak(bench: Bench, ring: Fake, *laps: float) -> None:
    bench.lap.run(0.0)
    for now in laps:
        ring.spoken, ring.waiting = (np.full(480, 0.25, np.float32),), 0
        bench.device.voices.append(np.full(480, 0.25, np.float32))
        bench.lap.run(now)


@pytest.mark.parametrize(
    ("app", "by_app", "in_game", "heard"),
    [(b"chain", "chain", 0.5, 0.5), (b"gone", "missing", 0.0, 0.25)],
)
def test_an_effect_that_does_not_fit_goes_empty_to_the_filter_and_runs_by_app(
    app: bytes, by_app: ByApp, in_game: float, heard: float
) -> None:
    ring = Fake(5)
    ring.hz, ring.answer = 48000, (2, 0)
    bench = Bench(ring)
    bench.chains[b"chain"] = Doubled()
    bench.inbox.append(Preset(1, b"", app))
    speak(bench, ring, 0.01)
    taken = [event for event in bench.events if isinstance(event, PresetTaken)]
    assert taken == [PresetTaken(1, 0, by_app)]
    assert (beats(ring)[-1], game(ring)) == (by_app == "chain", [in_game, 0.0, 0.0])
    assert bench.heard() == [heard]


@pytest.mark.parametrize(("ringed", "error"), [(True, 0), (False, NO_FILTER)])
def test_a_chain_that_breaks_closes_and_the_raw_voice_comes_back(
    ringed: bool, error: int
) -> None:
    ring = Fake(5)
    ring.hz, ring.answer = 48000, (2, 0)
    bench = Bench(ring if ringed else None)
    broken = Broken()
    bench.chains[b"broken"] = broken
    bench.inbox.append(Preset(1, b"", b"broken"))
    speak(bench, ring, 0.01, 0.02)
    said = [e for e in bench.events if isinstance(e, PresetTaken | ChainFailed)]
    assert said == [PresetTaken(1, error, "chain"), ChainFailed()]
    assert (broken.closed, bench.heard()) == (1, [0.25])
    assert beats(ring) == ([False, True, False] if ringed else [])
