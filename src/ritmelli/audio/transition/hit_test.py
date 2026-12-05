import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.messages import RATE
from ritmelli.audio.transition.hit import Heard, last_hit

AFTER = 20.0
PERIOD = 0.5
TWICE = np.zeros((RATE // 20 + RATE // 200, 2), np.float32)
TWICE[: RATE // 200, 0] = TWICE[RATE // 20 :, 0] = np.sqrt(8) * 10 ** (-26.5 / 20)


def dc(db: float) -> NDArray[np.float32]:
    return np.full((RATE // 100, 2), 10 ** (db / 20), np.float32)


def beats(near: float, far: int, sounds: dict[int, NDArray[np.float32]]) -> Heard:
    at = AFTER - far * PERIOD - 0.05
    x = np.zeros((round((AFTER - near * PERIOD + 0.15 - at) * RATE), 2), np.float32)
    for back, sound in sounds.items():
        on = round((AFTER - back * PERIOD - at) * RATE)
        x[on : on + len(sound)] = sound
    return at, x


@pytest.mark.parametrize(
    ("heard", "drop", "back"),
    [
        (
            beats(
                1, 30, {1: dc(-3.2), **{b: dc(10.0 * (b > 22)) for b in range(2, 31)}}
            ),
            0.0,
            1,
        ),
        (beats(1, 9, {b: dc(0.0) for b in range(1, 10)}), 0.0, 1),
        (beats(0, 29, {**{b: dc(-20.0) for b in range(30)}, 1: TWICE}), 0.0, 2),
        (beats(1, 29, {b: dc(-20.0 * (b < 9)) for b in range(1, 30)}), 0.0, None),
        (
            beats(1.02, 29, {**{b: dc(0.0) for b in range(1, 30)}, 2: dc(-20.0)}),
            AFTER - 0.1,
            None,
        ),
        (beats(1, 8, {b: dc(0.0) for b in range(1, 9)}), 0.0, None),
    ],
)
def test_the_last_hit_is_the_latest_beat_within_6_db_of_the_usual_peak(
    heard: Heard, drop: float, back: int | None
) -> None:
    hit = last_hit(heard, AFTER, PERIOD, drop)
    assert hit == (None if back is None else AFTER - back * PERIOD)
