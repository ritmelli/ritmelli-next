import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.voice_changer.f0 import Mel, MelSettings, coarse, f0_of

CENTS = (2000 + 20 * np.arange(360)).astype(np.float32)


def hz_of(cent: float) -> float:
    return 10 * 2 ** (cent / 1200)


def test_the_pitch_is_the_mean_of_the_cents_of_the_9_bins_around_the_peak() -> None:
    output = np.zeros((3, 360), np.float32)
    output[0, 0] = 0.5
    output[1, 359] = 0.6
    output[2, 155:166] = [0.3, 0.1, 0.2, 0.3, 0.4, 0.9, 0.5, 0.4, 0.3, 0.2, 0.7]
    hz, _ = f0_of(output, CENTS)
    near = output[2, 156:165]
    mean = float((CENTS[156:165] * near).sum() / near.sum())
    assert hz.tolist() == pytest.approx([hz_of(2000), hz_of(9180), hz_of(mean)])


def test_a_frame_on_the_floor_in_float32_and_a_silent_one_have_no_pitch() -> None:
    output = np.zeros((3, 360), np.float32)
    output[1, 100] = 0.1
    output[2, 100] = np.nextafter(np.float32(0.1), np.float32(1.0))
    with np.errstate(all="raise"):
        hz, _ = f0_of(output, CENTS)
    assert hz.tolist() == [0.0, 0.0, pytest.approx(hz_of(4000))]


def test_the_pitch_runs_on_the_take_along_axis_of_numpy_2_0(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    take = np.take_along_axis

    def axis_required(
        arr: NDArray[np.float32], indices: NDArray[np.intp], axis: int
    ) -> NDArray[np.float32]:
        return take(arr, indices, axis)

    monkeypatch.setattr(np, "take_along_axis", axis_required)
    output = np.zeros((1, 360), np.float32)
    output[0, 100] = 0.5
    hz, _ = f0_of(output, CENTS)
    assert hz.tolist() == [pytest.approx(hz_of(4000))]


def test_coarse_rounds_the_mel_of_the_pitch_to_a_note_from_1_to_255() -> None:
    notes = coarse(np.array([0.0, 507.0, 512.0, 2000.0], np.float32))
    assert notes.dtype == np.int64
    assert notes.tolist() == [1, 137, 139, 255]


def test_a_steady_input_has_the_same_mel_in_each_of_its_frames_and_one_more() -> None:
    base = np.zeros((3, 9), np.float32)
    base[0, 0], base[1, 3], base[2, 5] = 1.0, 0.1, 1.0
    mel = Mel(
        MelSettings(n_fft=16, hop=4, floor=1e-5), np.full(16, 2.0, np.float32), base
    )
    frames = mel(np.full(64, 0.5, np.float32))
    assert frames.dtype == np.float32
    wanted = [np.log(16.0), np.log(1e-5), np.log(np.sqrt(1e-9))]
    assert frames[0].tolist() == [pytest.approx(wanted, rel=1e-4)] * 17
