import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.messages import BLOCK, RATE
from ritmelli.audio.stretch import stretch as module
from ritmelli.audio.stretch.stretch import stretch, stretch_head, vinyl

SLOW = 0.95
HELD = 2 * RATE
RAMP = RATE // 2
TARGET = round(SLOW * HELD + RAMP * (1 + SLOW) / 2)
CLICK = (np.sin(np.arange(240) * np.pi / 12) * np.hanning(240)).astype(np.float32)


def cosines(at: NDArray[np.float64]) -> NDArray[np.float32]:
    hz = np.array([100.0, 500.0])
    return np.cos(2 * np.pi * hz * (at[:, None] + 0.5) / RATE).astype(np.float32)


def noise(frames: int) -> NDArray[np.float32]:
    return (0.1 * np.random.default_rng(7).standard_normal((frames, 2))).astype(
        np.float32
    )


def test_vinyl_reads_two_cosines_at_three_quarters_of_their_speed() -> None:
    x = cosines(np.arange(3 * RATE, dtype=np.float64))
    count = (len(x) - 3) * 4 // 3 + 2
    y = vinyl(x, np.full(count, 0.75))
    assert y.dtype == np.float32
    read = np.arange(count, dtype=np.float64) * 0.75
    assert np.abs(y - cosines(read)).max() < 2e-5


def test_clicks_stretched_at_0_95_land_where_the_speed_puts_them() -> None:
    x = np.zeros((TARGET, 2), np.float32)
    starts = np.arange(RATE // 5, round(SLOW * HELD) - RATE // 10, RATE // 4)
    for start in starts:
        x[start : start + len(CLICK)] += CLICK[:, None]
    out = stretch(x, SLOW, HELD, RAMP, TARGET)
    for start in starts:
        put = round(start / SLOW) - RATE // 100
        heard = np.correlate(out[put : put + RATE // 50 + len(CLICK), 0], CLICK)
        assert abs(put + int(np.argmax(heard)) - start / SLOW) <= RATE * 0.003


def test_a_steady_tone_comes_back_at_its_own_pitch() -> None:
    ramp = RATE // 10
    target = round(SLOW * HELD + ramp * (1 + SLOW) / 2)
    tone = np.sin(2 * np.pi * 1201 * np.arange(target) / RATE).astype(np.float32)
    out = stretch(np.stack([tone, tone], axis=1), SLOW, HELD, ramp, target)
    heard = np.abs(np.fft.rfft(out[RATE : 2 * RATE, 0]))
    assert abs(int(np.argmax(heard)) - 1201) <= 2


def test_the_stretch_has_no_gap_after_its_silent_start() -> None:
    x = noise(TARGET)
    out = stretch(x, SLOW, HELD, RAMP, TARGET)
    windows = out[RATE * 6 // 100 :].reshape(-1, RATE // 200, 2)
    quietest = np.sqrt(np.mean(windows * windows, axis=1)).min(axis=0)
    assert (20 * np.log10(quietest / np.sqrt(np.mean(x * x, axis=0))) > -6).all()


def test_the_lag_comes_out_and_the_last_20_ms_cross_back_to_the_track(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sent: list[NDArray[np.float32]] = []

    def late(y: NDArray[np.float32], speed: NDArray[np.float64]) -> NDArray[np.float32]:
        sent.append(y)
        return np.concatenate([np.zeros((100, 2)), y / 2, np.zeros((4000, 2))]).astype(
            np.float32
        )

    monkeypatch.setattr(module, "pitch_back", late)
    held = ramp = RATE // 2
    out = stretch(
        noise(RATE), SLOW, held, ramp, round(SLOW * held + ramp * (1 + SLOW) / 2)
    )
    join = RATE // 50
    back = np.linspace(0.5, 1.0, join)[:, None]
    assert np.abs(out[:-join] - sent[0][:-join] / 2).max() < 1e-6
    assert np.abs(out[-join:] - sent[0][-join:] * back).max() < 1e-6


def unchanged(
    y: NDArray[np.float32], speed: NDArray[np.float64]
) -> NDArray[np.float32]:
    return y


def test_the_head_keeps_the_whole_ramp_and_plays_on_at_1_to_a_block_start(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(module, "pitch_back", unchanged)
    speed, held, start, end, pad = 0.9995, RATE - 200, 3, 903, 300
    track = cosines(
        np.arange(-start * BLOCK, (end + 1 - start) * BLOCK, dtype=np.float64)
    )
    blocks = [track[i : i + BLOCK] for i in range(0, len(track), BLOCK)]
    assert stretch_head(blocks[:end], start, speed, held, pad) is None
    fitted = stretch_head(blocks, start, speed, RATE, pad)
    assert fitted is not None and fitted.ramp == 8 * RATE + 120
    head = stretch_head(blocks, start, speed, held, pad)
    assert head is not None and (head.ramp, head.from_block) == (8 * RATE, end)
    assert len(head.audio) == len(head.positions) == held + head.ramp + 380
    assert (pad + len(head.audio)) % BLOCK == 0
    assert head.positions[-1] + 1 == pytest.approx((end - start) * BLOCK, abs=1e-3)
    assert np.abs(np.diff(head.positions[held + head.ramp - 1 :]) - 1).max() < 1e-6
    assert np.abs(head.audio - cosines(head.positions)).max() < 2e-5
