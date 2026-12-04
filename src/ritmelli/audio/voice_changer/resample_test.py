import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.voice_changer.resample import Resampler


def windowed_sinc(down: int, up: int, width: int, taps: int) -> NDArray[np.float32]:
    cut = min(1.0, up / down)
    distance = np.arange(taps) - width - np.arange(up)[:, None] * down / up
    hann = 0.5 * (1 + np.cos(np.pi * distance / (width + 1)))
    window = np.where(np.abs(distance) <= width + 1, hann, 0.0)
    return (cut * np.sinc(cut * distance) * window)[:, None, :].astype(np.float32)


@pytest.mark.parametrize(
    ("source", "target", "down", "up", "width", "taps", "hz", "size"),
    [
        (48000, 16000, 3, 1, 19, 41, 1000.0, 16001),
        (32000, 48000, 2, 3, 7, 16, 300.0, 48002),
    ],
)
def test_a_sine_comes_out_at_the_target_rate_in_step_and_rounded_up_in_length(
    source: int,
    target: int,
    down: int,
    up: int,
    width: int,
    taps: int,
    hz: float,
    size: int,
) -> None:
    kernel = windowed_sinc(down, up, width, taps)
    sine = np.sin(2 * np.pi * hz * np.arange(source + 1) / source).astype(np.float32)
    out = Resampler(kernel, source, target, width)(sine)
    wanted = np.sin(2 * np.pi * hz * np.arange(size) / target)
    assert out.shape == (size,)
    assert np.abs(out - wanted)[100:-100].max() < 0.01
