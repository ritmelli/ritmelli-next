import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.core.splice import Splice
from ritmelli.audio.feeder import Kept
from ritmelli.audio.messages import RATE
from ritmelli.audio.transition import beat_plan_test, fade_plan_test
from ritmelli.audio.transition.beat_plan_test import CLICKS, decoded, music
from ritmelli.audio.transition.beat_plan_test import no_rubber_band as no_rubber_band
from ritmelli.audio.transition.fade_plan_test import clicks
from ritmelli.audio.transition.planner import Planned, plan
from ritmelli.audio.transition.planner_test import GENERATION, played

LATE = RATE // 50


def drifted(y: NDArray[np.float32], _: NDArray[np.float64]) -> NDArray[np.float32]:
    return np.concatenate([np.zeros((LATE, 2), np.float32), y[:-LATE]])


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
    monkeypatch.setattr("ritmelli.audio.stretch.stretch.pitch_back", drifted)
    splice = Splice(3600)
    planned = plan(out, -1000.0, into, 0.0, splice, GENERATION)
    assert isinstance(planned, Planned)
    audio = played(splice)[0]
    assert clicks(planned.at_block, audio, [beat]) == pytest.approx([beat], abs=0.005)


@pytest.mark.parametrize(
    ("out", "into"),
    [
        (beat_plan_test.SECO, decoded(music(40.0, 103.0, 6.2, 0.1, CLICKS))),
        (fade_plan_test.OUT, decoded(music(40.0, 102.5, 4.1, 0.1, CLICKS))),
    ],
)
def test_a_next_track_whose_beats_start_past_its_first_seconds_has_no_phase(
    out: Kept, into: Kept
) -> None:
    planned = plan(out, 0.0, into, 0.0, Splice(3600), GENERATION)
    assert isinstance(planned, Planned) and planned.plan.reason == "no_phase"
