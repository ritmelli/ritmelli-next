import numpy as np
import pytest
from numpy.typing import NDArray
from scipy import signal

from ritmelli.audio.messages import RATE
from ritmelli.audio.stretch import stretch as module
from ritmelli.audio.stretch.stretch import stretch_out
from ritmelli.audio.stretch.stretch_test import noise
from ritmelli.audio.stretch.tuning import RAMP_MIN_S

RAMP = RATE // 2
TONE_HZ = 1201
BAND = signal.butter(4, [200.0, 500.0], "bandpass", output="sos", fs=RATE)
ATTACK = int(0.12 * RATE)


def band(x: NDArray[np.float32] | NDArray[np.float64]) -> NDArray[np.float32]:
    return signal.sosfilt(BAND, x, 0).astype(np.float32)


def attacks() -> tuple[NDArray[np.float32], list[int]]:
    rng = np.random.default_rng(7)
    x = 0.3 * np.sin(2 * np.pi * TONE_HZ * np.arange(3 * RATE) / RATE)
    fall = np.exp(-np.arange(ATTACK) / RATE / 0.03)
    fall[:48] *= np.arange(48) / 48
    starts = [tenths * RATE // 10 for tenths in range(3, 22, 6)]
    for start in starts:
        burst = band(rng.standard_normal(ATTACK + RATE // 10))[RATE // 10 :]
        x[start : start + ATTACK] += 0.4 * fall * burst / np.abs(burst).max()
    return np.stack([x, x], axis=1).astype(np.float32), starts


@pytest.mark.parametrize("speed", [0.98, 1.02])
def test_attacks_land_where_their_positions_say_and_the_tone_comes_back(
    speed: float,
) -> None:
    x, starts = attacks()
    out, positions = stretch_out(x, speed, RAMP)
    heard, played = band(x[:, 0]), band(out[:, 0])
    near, search = RATE // 10, RATE * 12 // 100
    for start in starts:
        at = int(np.searchsorted(positions, start))
        fit = signal.correlate(
            played[at - search : at + search + near],
            heard[start : start + near],
            "valid",
        )
        assert abs(search - int(np.argmax(fit))) <= RATE * 0.002
    tail = out[RAMP + RATE // 4 : RAMP + RATE // 4 + RATE, 0]
    assert abs(int(np.argmax(np.abs(np.fft.rfft(tail)))) - TONE_HZ) <= 5


@pytest.mark.parametrize("speed", [0.98, 1.02])
def test_no_5_ms_of_the_first_300_ms_falls_3_db_under_the_track(speed: float) -> None:
    ramp = int(RAMP_MIN_S * RATE)
    x = np.repeat(noise(ramp + RATE // 2)[:, :1], 2, axis=1)
    out, _ = stretch_out(x, speed, ramp)
    windows = out[: RATE * 3 // 10].reshape(-1, RATE // 200, 2)
    quietest = np.sqrt(np.mean(windows * windows, axis=1)).min()
    assert 20 * np.log10(quietest / np.sqrt(np.mean(x[: RATE * 3 // 10] ** 2))) >= -3


def test_inputs_shorter_than_the_warm_up_and_its_join_come_back_whole() -> None:
    for frames in (RATE * 5 // 100, RATE * 75 // 1000):
        out, positions = stretch_out(noise(frames), 1.01, frames // 2)
        assert out.shape == (len(positions), 2)
        assert frames - 2 - 2 * 1.01 < positions[-1] <= frames - 2 - 1.01


def test_the_speed_eases_in_half_a_cosine_and_the_start_crosses_into_the_rubber_band(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sent: list[NDArray[np.float32]] = []

    def halved(
        y: NDArray[np.float32], speed: NDArray[np.float64]
    ) -> NDArray[np.float32]:
        sent.append(y)
        return (y / 2).astype(np.float32)

    monkeypatch.setattr(module, "pitch_back", halved)
    out, positions = stretch_out(noise(RATE), 0.98, RAMP)
    went = np.diff(positions)
    assert went[0] == 1.0
    assert went[RAMP // 2] == pytest.approx(0.99, abs=1e-9)
    assert np.abs(went[RAMP:] - 0.98).max() < 1e-9
    assert RATE - 2 - 2 * 0.98 < positions[-1] <= RATE - 2 - 0.98
    y, warm, joined = sent[0], RATE * 6 // 100, RATE * 8 // 100
    rise = np.linspace(0.0, 1.0, joined - warm, dtype=np.float32)[:, None]
    assert np.array_equal(out[:warm], y[:warm])
    crossed = y[warm:joined] * (1 - rise) + y[warm:joined] / 2 * rise
    assert np.array_equal(out[warm:joined], crossed)
    assert np.array_equal(out[joined:], y[joined:] / 2)
