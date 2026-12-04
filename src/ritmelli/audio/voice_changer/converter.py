import math
from collections.abc import Callable, Mapping
from typing import Any, NamedTuple, Protocol

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from numpy.typing import NDArray

from ritmelli.audio.messages import BLOCK, RATE
from ritmelli.audio.voice_changer.f0 import Mel, coarse, f0_of
from ritmelli.audio.voice_changer.loudness_match import LoudnessMatch
from ritmelli.audio.voice_changer.resample import Resampler
from ritmelli.audio.voice_changer.tuning import (
    BATCH,
    CROSSFADE,
    DECODER_LEFT,
    DECODER_RIGHT,
    ENCODER_WINDOW,
    FREEZE,
    MARGIN,
    PAST_S,
    PAUSE,
    PITCH_S,
    SEAM_S,
    SEED,
    SHORTEST,
    SPEECH_SPREAD,
    WARM,
    WARM_AFTER_TRIM,
)

CONTENT_RATE = 16000
LATENT = 192
NOISE_SCALE = 0.66666
WINDOW = int(ENCODER_WINDOW)
STEP = int(BATCH) // BLOCK
FUTURE = int(SEAM_S * RATE) // BLOCK
FRESH = int(FREEZE) + STEP
HEARD = (int(BATCH) + int(SEAM_S * RATE) + int(PAST_S * RATE)) * CONTENT_RATE // RATE
DECODED = int(DECODER_LEFT) + STEP + int(DECODER_RIGHT)
START = WINDOW - FUTURE - STEP - int(DECODER_LEFT)
FADE_IN = np.sin(0.5 * np.pi * np.linspace(0.0, 1.0, int(CROSSFADE))) ** 2


class Model(Protocol):
    @property
    def inputs(self) -> tuple[str, ...]: ...

    def run(self, inputs: Mapping[str, NDArray[Any]]) -> list[NDArray[Any]]: ...


class Models(NamedTuple):
    content: Model
    f0: Model
    encoder: Model
    decoder: Model


class Reference(NamedTuple):
    mel: Mel
    cents: NDArray[np.float32]
    to_16k: Resampler
    to_48k: Resampler
    model_rate: int
    model_block: int


def phrase_start(pitch: NDArray[np.float32]) -> int:
    spread = int(SPEECH_SPREAD)
    voiced = np.pad(pitch != 0, spread)
    spoken = sliding_window_view(voiced, 2 * spread + 1).any(axis=1)
    if not spoken.any():
        return WINDOW - int(SHORTEST)
    quiet = np.flatnonzero(~spoken)
    runs = np.split(quiet, np.flatnonzero(np.diff(quiet) != 1) + 1)
    pauses = [run for run in runs if len(run) >= PAUSE and run[-1] != WINDOW - 1]
    return min(int(pauses[-1][-int(MARGIN)]), WINDOW - int(SHORTEST)) if pauses else 0


class Timeline:
    def __init__(self, models: Models, latent_noise: NDArray[np.float32]) -> None:
        self.heard = np.zeros(HEARD, np.float32)
        self.pitch = np.zeros(WINDOW, np.float32)
        self.frozen_f0 = self.pitch[:0]
        self.tail = np.zeros_like(FADE_IN)
        self.phase = 0.0
        self.count = 0
        self.match = LoudnessMatch()
        feats = models.content.run({"audio": self.heard[None]})[0]
        self.content = np.repeat(feats[:, feats.shape[1] // 2, None], WINDOW, axis=1)
        mean, logs = encode(models.encoder, self.content, self.pitch)
        self.latent = mean + np.exp(logs) * latent_noise * NOISE_SCALE


def encode(
    encoder: Model, content: NDArray[np.float32], pitch: NDArray[np.float32]
) -> list[NDArray[Any]]:
    start = phrase_start(pitch)
    order = (np.arange(WINDOW) - WINDOW) % (WINDOW - start) + start
    return encoder.run(
        {"phone": content[:, order], "pitch": coarse(pitch[order])[None]}
    )


class Converter:
    def __init__(
        self, reference: Reference, models: Models, semitone_shift: float
    ) -> None:
        self._reference = reference
        self._models = models
        self.semitone_shift = semitone_shift
        latent = np.random.default_rng(int(SEED)).standard_normal((1, LATENT, WINDOW))
        self._latent_noise = latent.astype(np.float32)
        source = np.random.default_rng(int(SEED) + 1)
        size = (WINDOW - START) * reference.model_block
        self._source_noise = source.standard_normal(size).astype(np.float32)
        self._now = Timeline(models, self._latent_noise)

    @property
    def frozen_f0(self) -> NDArray[np.float32]:
        return self._now.frozen_f0

    def shift_to(self, semitones: float) -> None:
        self.semitone_shift = semitones
        self._now = Timeline(self._models, self._latent_noise)

    def warm(self, trim: Callable[[], None]) -> None:
        silence = np.zeros(int(BATCH), np.float32)
        for _ in range(int(WARM)):
            self.convert(silence)
        trim()
        for _ in range(int(WARM_AFTER_TRIM)):
            self.convert(silence)
        self.shift_to(self.semitone_shift)

    def convert(self, batch: NDArray[np.float32]) -> NDArray[np.float32]:
        now = self._now
        heard = self._reference.to_16k(batch)
        now.heard = np.concatenate([now.heard[len(heard) :], heard])
        now.match.hear(batch)
        self._follow_pitch(now)
        self._follow_content(now)
        self._follow_latent(now)
        out = self._crossfade(now, self._decode(now))
        return out * now.match.gain(out)

    def _follow_pitch(self, now: Timeline) -> None:
        mel = self._reference.mel(now.heard[-int(PITCH_S * CONTENT_RATE) :])
        output = self._models.f0.run({"mel": mel})[0][0]
        hz = f0_of(output, self._reference.cents)[0][:-1]
        now.frozen_f0 = hz[-FRESH : -int(FREEZE)]
        shifted = hz[-FRESH:] * 2 ** (self.semitone_shift / 12)
        now.pitch = np.concatenate([now.pitch[STEP : STEP - FRESH], shifted])

    def _follow_content(self, now: Timeline) -> None:
        feats = self._models.content.run({"audio": now.heard[None]})[0]
        content = np.repeat(np.concatenate([feats, feats[:, -1:]], 1), 2, axis=1)
        kept = now.content[:, STEP : STEP - FRESH]
        now.content = np.concatenate([kept, content[:, -FRESH:]], 1)

    def _follow_latent(self, now: Timeline) -> None:
        mean, logs = encode(self._models.encoder, now.content, now.pitch)
        noise = np.random.default_rng([int(SEED), now.count])
        now.count += 1
        drawn = noise.standard_normal((1, LATENT, STEP)).astype(np.float32)
        kept = self._latent_noise[:, :, STEP:]
        self._latent_noise = np.concatenate([kept, drawn], 2)
        size = STEP * self._reference.model_block
        drawn = noise.standard_normal(size).astype(np.float32)
        self._source_noise = np.concatenate([self._source_noise[size:], drawn])
        fresh = FUTURE + STEP
        latent = mean + np.exp(logs) * self._latent_noise * NOISE_SCALE
        kept = now.latent[:, :, STEP : STEP - fresh]
        now.latent = np.concatenate([kept, latent[:, :, -fresh:]], 2)

    def _decode(self, now: Timeline) -> NDArray[np.float32]:
        block = self._reference.model_block
        decoder = self._models.decoder
        latent = now.latent[:, ::-1, START : START + DECODED]
        voice = decoder.run(
            {
                decoder.inputs[0]: latent,
                "nsff0": now.pitch[None, START : START + DECODED],
                "ruido_fonte": self._source_noise[None, : DECODED * block, None],
                "fase0": np.full((1, 1, 1), now.phase, np.float32),
            }
        )[0][0, 0]
        rate = self._reference.model_rate
        turns = math.fsum(now.pitch[START : START + STEP]) * block / rate
        now.phase += turns
        now.phase -= math.floor(now.phase)
        return voice

    def _crossfade(
        self, now: Timeline, voice: NDArray[np.float32]
    ) -> NDArray[np.float32]:
        start = int(DECODER_LEFT) * BLOCK
        out = self._reference.to_48k(np.clip(voice, -1.0, 1.0))
        out = out[start : start + int(BATCH) + int(CROSSFADE)]
        faded = now.tail * (1 - FADE_IN) + out[: int(CROSSFADE)] * FADE_IN
        out[: int(CROSSFADE)] = faded
        now.tail = out[int(BATCH) :]
        return out[: int(BATCH)]
