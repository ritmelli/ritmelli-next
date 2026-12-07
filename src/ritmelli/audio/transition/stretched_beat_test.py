from typing import Any

import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.beat import grid
from ritmelli.audio.core.splice import Splice
from ritmelli.audio.feeder import Kept
from ritmelli.audio.messages import BLOCK, RATE
from ritmelli.audio.stretch.stretch import Stretched, stretch_head
from ritmelli.audio.transition import beat_plan_test, fade_plan_test
from ritmelli.audio.transition.beat_plan_test import CLICKS, decoded, goes_on, music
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
    splice = Splice(3600)
    planned = plan(out, -1000.0, into, 0.0, splice, GENERATION)
    assert isinstance(planned, Planned)
    landed = clicks(planned.at_block, played(splice)[0], [beat])[0]
    assert landed == pytest.approx(beat, abs=0.005)
    at = planned.plan.at
    found = clicks(0, heard[-1][:, 0], [beat - at])[0]
    assert landed == pytest.approx(at + found, abs=0.001)


@pytest.mark.parametrize(
    ("out", "bpm", "first", "made"),
    [
        (beat_plan_test.SECO, 103.0, 6.2, (None, False)),
        (fade_plan_test.OUT, 102.5, 4.1, ("no_phase", False)),
        (fade_plan_test.OUT, 102.5, 3.2, (None, True)),
    ],
)
def test_a_next_track_is_stretched_only_if_it_beats_in_its_first_seconds(
    out: Kept, bpm: float, first: float, made: tuple[str | None, bool]
) -> None:
    into = decoded(music(40.0, bpm, first, 0.1, CLICKS))
    planned = plan(out, 0.0, into, 0.0, Splice(3600), GENERATION)
    assert isinstance(planned, Planned)
    assert (planned.plan.reason, planned.plan.held > 0) == made


def test_a_next_track_decoded_just_past_its_stretch_plays_it_as_it_came_and_goes_on(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    made: list[Stretched | None] = []

    def spied(*args: Any) -> Stretched | None:
        made.append(stretch_head(*args))
        return made[-1]

    monkeypatch.setattr("ritmelli.audio.transition.beat_plan.stretch_head", spied)
    into = beat_plan_test.NEXT._replace(blocks=beat_plan_test.NEXT.blocks[:3394])
    splice = Splice(3600)
    planned = plan(beat_plan_test.SECO, -1000.0, into, 0.0, splice, GENERATION)
    assert isinstance(planned, Planned) and planned.plan.held > 0
    audio, seconds = played(splice)
    steps = np.diff(seconds) * RATE / BLOCK
    on = steps[np.flatnonzero(steps)[0] + 1 :]
    assert np.abs(np.diff(on)).max() < 1e-3
    assert on[-12:] == pytest.approx(np.ones(12), abs=1e-3)
    goes_on(into, planned, audio)
    [stretched] = made
    assert stretched is not None
    rest = round(planned.in_seconds * RATE) - stretched.from_block * BLOCK
    ramp = audio[len(audio) - rest - 8 * RATE : len(audio) - rest]
    assert ramp.tolist() == stretched.audio[-8 * RATE :, 0].tolist()
