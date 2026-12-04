from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any, NamedTuple

import numpy as np
import pytest
from numpy.lib.stride_tricks import sliding_window_view
from numpy.typing import NDArray

from ritmelli.audio.voice_changer.converter import (
    Converter,
    Models,
    Reference,
    phrase_start,
)
from ritmelli.audio.voice_changer.f0 import Mel, MelSettings
from ritmelli.audio.voice_changer.resample import Resampler
from ritmelli.audio.voice_changer.resample_test import windowed_sinc
from ritmelli.audio.voice_changer.tuning import BATCH

Feeds = Mapping[str, NDArray[Any]]
GOLDEN = Path(__file__).with_name("fixtures") / "converter-v0.7.0.npy"
SPEAKER_HZ = 150.0
LINE = np.zeros(360, np.float32)
LINE[176:185] = [0.05, 0.1, 0.2, 0.6, 1.0, 0.6, 0.2, 0.1, 0.05]


class Fake(NamedTuple):
    shapes: dict[str, tuple[int, ...]]
    answer: Callable[[Feeds], NDArray[Any]]

    @property
    def inputs(self) -> tuple[str, ...]:
        return tuple(self.shapes)

    def run(self, inputs: Feeds) -> list[NDArray[Any]]:
        for name, shape in self.shapes.items():
            assert inputs[name].shape == shape
            assert inputs[name].dtype == (np.int64 if name == "pitch" else np.float32)
        return list(self.answer(inputs).astype(np.float32))


def content(feeds: Feeds) -> NDArray[Any]:
    frames = sliding_window_view(feeds["audio"][0], 400)[::320]
    level = np.abs(frames).mean(axis=1) + np.arange(68) / 1000
    return np.repeat(level[None, None, :, None], 768, axis=3)


def pitch_of(feeds: Feeds) -> NDArray[Any]:
    return np.where(feeds["mel"].max(axis=2, keepdims=True) > -9, LINE, 0)[None]


def encode(feeds: Feeds) -> NDArray[Any]:
    phone = feeds["phone"]
    mean = phone[:, :, :192].transpose(0, 2, 1) + phone.mean() / 10
    mean += feeds["pitch"].mean() / 1000
    return np.stack([mean, np.zeros_like(mean)])


def decode(feeds: Feeds) -> NDArray[Any]:
    hz = np.repeat(feeds["nsff0"][0], 320)
    turns = feeds["fase0"][0, 0, 0] + np.cumsum(hz / 32000.0)
    latent = (feeds["z"][0] * np.linspace(0, 2, 192)[:, None]).mean()
    wave = (0.3 + latent) * np.sin(2 * np.pi * turns) * np.sign(hz)
    wave += latent / 100 + feeds["ruido_fonte"].mean() / 100
    return wave[None, None, None]


class Trimmed(Exception):
    pass


def stop_at_the_trim() -> None:
    raise Trimmed


def reference_and_models() -> tuple[Reference, Models]:
    base = np.full((128, 513), 1 / 513, np.float32)
    cents = 1200 * np.log2(SPEAKER_HZ / 10) + 20 * np.arange(-180, 180)
    reference = Reference(
        Mel(MelSettings(1024, 160, 1e-5), np.hanning(1024).astype(np.float32), base),
        cents.astype(np.float32),
        Resampler(windowed_sinc(3, 1, 19, 41), 48000, 16000, 19),
        Resampler(windowed_sinc(2, 3, 7, 16), 32000, 48000, 7),
        32000,
        320,
    )
    shapes = {"z": (1, 192, 32), "nsff0": (1, 32), "ruido_fonte": (1, 10240, 1)}
    models = Models(
        Fake({"audio": (1, 22080)}, content),
        Fake({"mel": (1, 101, 128)}, pitch_of),
        Fake({"phone": (1, 334, 768), "pitch": (1, 334)}, encode),
        Fake({**shapes, "fase0": (1, 1, 1)}, decode),
    )
    return reference, models


def converter(semitones: float) -> Converter:
    return Converter(*reference_and_models(), semitones)


def through(changer: Converter, raw: NDArray[np.float32]) -> NDArray[np.float32]:
    batches = raw.reshape(-1, int(BATCH))
    return np.concatenate([changer.convert(batch) for batch in batches])


def voice(seconds: float) -> NDArray[np.float32]:
    t = np.arange(round(seconds * 48000)) / 48000
    return (0.1 * np.sin(2 * np.pi * 200 * t)).astype(np.float32)


def silence(seconds: float) -> NDArray[np.float32]:
    return np.zeros(round(seconds * 48000), np.float32)


def peak(x: NDArray[np.float32]) -> tuple[float, float]:
    power = np.abs(np.fft.rfft(x * np.hanning(len(x)), 8 * len(x))) ** 2
    hz = np.fft.rfftfreq(8 * len(x), 1 / 48000)
    top = hz[int(power[1:].argmax()) + 1]
    return top, float(power[np.abs(hz - top) <= 8].sum() / power.sum())


@pytest.mark.timeout(10)
def test_the_pitch_comes_out_shifted_and_the_wave_clean_across_batches() -> None:
    changer = converter(9)
    out = through(changer, voice(3.04))
    hz, clean = peak(out[-48000:])
    assert (np.isfinite(out).all(), clean > 0.98) == (True, True)
    assert hz == pytest.approx(SPEAKER_HZ * 2 ** (9 / 12), abs=1.0)
    assert changer.frozen_f0.tolist() == pytest.approx([SPEAKER_HZ] * 8, abs=0.5)


@pytest.mark.timeout(10)
def test_a_shift_to_0_brings_the_pitch_back_to_the_speaker() -> None:
    changer = converter(9)
    through(changer, voice(1.52))
    changer.shift_to(0)
    cleared = changer.frozen_f0.size
    hz, clean = peak(through(changer, voice(2.0))[-48000:])
    assert (changer.semitone_shift, cleared, clean > 0.98) == (0, 0, True)
    assert hz == pytest.approx(SPEAKER_HZ, abs=1.0)


@pytest.mark.timeout(10)
def test_silence_comes_out_silent_with_no_pitch() -> None:
    changer = converter(9)
    through(changer, voice(1.04))
    out = through(changer, silence(2.0))
    assert float(np.sqrt((out[-24000:] ** 2).mean())) < 1e-4
    assert changer.frozen_f0.tolist() == [0.0] * 8


@pytest.mark.timeout(10)
def test_the_encoder_hears_only_the_phrase_after_a_pause() -> None:
    for pause, same in ((0.68, True), (0.67, False)):
        tail = np.concatenate([silence(pause), voice(1.92 - pause)])
        early = through(converter(9), np.concatenate([voice(0.4), silence(1.6), tail]))
        late = through(converter(9), np.concatenate([silence(1.6), voice(0.4), tail]))
        assert np.array_equal(early[-24000:], late[-24000:]) is same
    assert phrase_start(np.full(334, SPEAKER_HZ, np.float32)) == 0


@pytest.mark.timeout(10)
def test_a_voice_with_pauses_and_a_shift_gives_the_output_of_v0_7_0() -> None:
    speech = [silence(0.4), voice(0.8), silence(0.72), voice(0.48) * 10]
    out = through(converter(9), np.concatenate(speech))
    np.testing.assert_allclose(out[::8], np.load(GOLDEN), rtol=0, atol=1e-6)


@pytest.mark.timeout(10)
def test_the_warm_up_trims_between_its_batches_and_keeps_only_its_noise() -> None:
    stopped, plain, warmed, twin, fresh = (converter(9) for _ in range(5))
    with pytest.raises(Trimmed):
        stopped.warm(stop_at_the_trim)
    through(plain, silence(0.32))
    trims: list[None] = []
    warmed.warm(lambda: trims.append(None))
    through(twin, voice(0.48))
    twin.shift_to(9)
    outs = [
        through(each, voice(0.08)) for each in (stopped, plain, warmed, twin, fresh)
    ]
    assert trims == [None]
    assert np.array_equal(outs[0], outs[1])
    assert np.array_equal(outs[2], outs[3])
    assert not np.array_equal(outs[2], outs[4])
