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
    read = np.arange(count, dtype=np.float64) * 0.75
    y = vinyl(x, read)
    assert y.dtype == np.float32
    assert np.abs(y - cosines(read)).max() < 2e-5


def test_clicks_stretched_at_0_95_land_where_the_speed_puts_them() -> None:
    x = np.zeros((TARGET, 2), np.float32)
    starts = np.arange(RATE // 5, round(SLOW * HELD) - RATE // 10, RATE // 4)
    for start in starts:
        x[start : start + len(CLICK)] += CLICK[:, None]
    out, _ = stretch(x, SLOW, HELD, RAMP, TARGET)
    for start in starts:
        put = round(start / SLOW) - RATE // 100
        heard = np.correlate(out[put : put + RATE // 50 + len(CLICK), 0], CLICK)
        assert abs(put + int(np.argmax(heard)) - start / SLOW) <= RATE * 0.003


def test_a_steady_tone_comes_back_at_its_own_pitch() -> None:
    ramp = RATE // 10
    target = round(SLOW * HELD + ramp * (1 + SLOW) / 2)
    tone = np.sin(2 * np.pi * 1201 * np.arange(target) / RATE).astype(np.float32)
    out, _ = stretch(np.stack([tone, tone], axis=1), SLOW, HELD, ramp, target)
    heard = np.abs(np.fft.rfft(out[RATE : 2 * RATE, 0]))
    assert abs(int(np.argmax(heard)) - 1201) <= 2


def test_the_stretch_has_no_gap_after_its_silent_start() -> None:
    x = noise(TARGET)
    out, _ = stretch(x, SLOW, HELD, RAMP, TARGET)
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
    out, _ = stretch(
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


def test_the_head_keeps_the_whole_ramp_and_ends_on_its_target_block(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(module, "pitch_back", unchanged)
    reads: list[tuple[int, float]] = []

    def read(x: NDArray[np.float32], at: NDArray[np.float64]) -> NDArray[np.float32]:
        reads.append((len(x), at[-1]))
        return vinyl(x, at)

    monkeypatch.setattr(module, "vinyl", read)
    speed, held, start, end = 0.9995, RATE - 200, 3, 903
    track = cosines(
        np.arange(-start * BLOCK, (end + 1 - start) * BLOCK, dtype=np.float64)
    )
    blocks = np.split(track, end + 1)
    assert stretch_head(blocks[: end - 1], start, speed, held) is None
    ends_short = [*blocks[: end - 1], blocks[end - 1][: BLOCK - 1]]
    assert stretch_head(ends_short, start, speed, held) is None
    fitted = stretch_head(blocks, start, 0.9935, 40150)
    assert fitted is not None
    assert (fitted.ramp, fitted.from_block) == (8 * RATE + 240, 884)
    steps = np.diff(fitted.positions)[40150:] - 1
    assert steps[fitted.ramp // 2] / steps[0] == pytest.approx(0.5, abs=1e-7)
    head = stretch_head(blocks[:end], start, speed, held)
    assert head is not None and (head.ramp, head.from_block) == (8 * RATE, end - 1)
    assert len(head.audio) == len(head.positions) == held + head.ramp
    assert head.positions[-1] + 1 == pytest.approx((end - 1 - start) * BLOCK, abs=1e-3)
    assert np.abs(head.audio - cosines(head.positions)).max() < 2e-5
    assert len(reads) == 2 and all(int(last) + 2 < frames for frames, last in reads)
