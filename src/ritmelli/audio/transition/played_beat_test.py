import numpy as np
import pytest

from ritmelli.audio.beat.downbeat import Downbeat
from ritmelli.audio.core.splice import Splice
from ritmelli.audio.messages import RATE
from ritmelli.audio.transition.beat_plan_test import NEXT, SECO
from ritmelli.audio.transition.beat_plan_test import no_rubber_band as no_rubber_band
from ritmelli.audio.transition.cut_test import FIVE_MS
from ritmelli.audio.transition.hit import played_beat
from ritmelli.audio.transition.model_plan_test import Beats
from ritmelli.audio.transition.planner import Planned, plan
from ritmelli.audio.transition.planner_test import GENERATION, played


@pytest.mark.parametrize(
    ("downbeat", "beat"), [(None, 0.6), (Beats(0.5, 0.1), 0.5), (Beats(10.0, 0.1), 0.6)]
)
def test_the_beat_of_the_echo_is_the_one_of_steady_beats_of_the_model(
    downbeat: Downbeat | None, beat: float
) -> None:
    heard = np.zeros((30 * RATE, 2), np.float32)
    assert played_beat(downbeat, heard, 0.6) == pytest.approx(beat)


def test_the_echo_repeats_at_the_beat_the_model_hears_in_30_s_of_the_next() -> None:
    splice, model = Splice(3600), Beats(0.5, 0.1)
    planned = plan(SECO, 0.0, NEXT, -1000.0, splice, GENERATION, model)
    assert isinstance(planned, Planned)
    a, p = played(splice)[0], planned.plan
    closed, every = round(p.fade_out * RATE), round(0.5 / p.speed * RATE)
    echo, size = closed + FIVE_MS, every - FIVE_MS
    beats = np.stack([a[echo + n * every :][:size] for n in range(6)])
    assert beats == pytest.approx(beats[0] * 0.5 ** np.arange(6)[:, None], abs=1e-7)
    assert model.heard == [(30 * RATE,)]
