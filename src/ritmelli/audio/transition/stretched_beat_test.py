from typing import Any

import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.beat import grid
from ritmelli.audio.core.splice import Splice
from ritmelli.audio.feeder import Kept
from ritmelli.audio.messages import BLOCK, RATE
from ritmelli.audio.transition import beat_plan_test, fade_plan_test
from ritmelli.audio.transition.beat_plan_test import CLICKS, decoded, music
from ritmelli.audio.transition.beat_plan_test import no_rubber_band as no_rubber_band
from ritmelli.audio.transition.fade_plan_test import clicks
from ritmelli.audio.transition.planner import Planned, plan
from ritmelli.audio.transition.planner_test import GENERATION, played

LATE = RATE // 50


def swayed(y: NDArray[np.float32], speed: NDArray[np.float64]) -> NDArray[np.float32]:
    late = LATE + round(speed.sum()) % BLOCK
    return np.concatenate([np.zeros((late, 2), np.float32), y[:-late]])


@pytest.mark.parametrize(
    ("out", "into", "beat"),
    [
        (beat_plan_test.SECO, beat_plan_test.NEXT, 35.9),
        (fade_plan_test.OUT, fade_plan_test.NEXT, 30.5),
    ],
)
def test_a_next_track_the_stretch_makes_late_still_lands_its_first_beat_on_the_beat(
    monkeypatch: pytest.MonkeyPatch, out: Kept, into: Kept, beat: float
) -> None:
    monkeypatch.setattr("ritmelli.audio.stretch.stretch.pitch_back", swayed)
    heard: list[NDArray[np.float32]] = []

    def measured(*args: Any) -> tuple[float, float]:
        heard.append(args[0])
        return grid.phase(*args)

    monkeypatch.setattr("ritmelli.audio.transition.beat_plan.phase", measured)
    splice = Splice(4400)
    planned = plan(out, -1000.0, into, 0.0, splice, GENERATION)
    assert isinstance(planned, Planned)
    landed = clicks(planned.at_block, played(splice)[0], [beat])[0]
    assert landed == pytest.approx(beat, abs=0.005)
    at = planned.plan.at
    found = clicks(0, heard[-1][:, 0], [beat - at])[0]
    assert landed == pytest.approx(at + found, abs=0.001)


@pytest.mark.parametrize(
    ("out", "bpm", "first", "reason"),
    [
        (beat_plan_test.SECO, 103.0, 6.2, "no_phase"),
        (beat_plan_test.SECO, 110.0, 8.2, "no_phase"),
        (fade_plan_test.OUT, 102.5, 4.1, "no_phase"),
        (fade_plan_test.OUT, 102.5, 3.2, None),
    ],
)
def test_a_next_track_is_on_the_beat_only_if_it_beats_in_its_first_seconds(
    out: Kept, bpm: float, first: float, reason: str | None
) -> None:
    into = decoded(music(40.0, bpm, first, 0.1, CLICKS))
    planned = plan(out, 0.0, into, 0.0, Splice(3600), GENERATION)
    assert isinstance(planned, Planned) and planned.plan.reason == reason
