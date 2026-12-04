import math
from collections import deque

import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.core.deck import Deck
from ritmelli.audio.core.meters import Levels
from ritmelli.audio.core.mixer import Mixer
from ritmelli.audio.core.mixer_test import TUNING
from ritmelli.audio.core.splice import Splice
from ritmelli.audio.messages import (
    BLOCK,
    CHANNELS,
    RATE,
    AudioCommand,
    AudioEvent,
    Load,
    MusicGain,
    Started,
)

HALF = 1500
DECK_BLOCKS = 8
PEAK = 10 ** (-6 / 20)


def sine(hz: float) -> NDArray[np.float32]:
    blocks = HALF + DECK_BLOCKS
    wave = PEAK * np.sin(2 * math.pi * hz * np.arange(blocks * BLOCK) / RATE)
    return np.repeat(wave.astype(np.float32), CHANNELS).reshape(blocks, BLOCK, CHANNELS)


class FedAhead(Deck):
    def __init__(self) -> None:
        super().__init__(DECK_BLOCKS)
        self.sines = {1: sine(440.0), 2: sine(880.0)}
        self.fed = 0

    def switch(self, generation: int, seconds: float) -> None:
        super().switch(generation, seconds)
        self.fed = 0

    def take(self) -> NDArray[np.float32] | None:
        while self.put(self.generation, self.sines[self.generation][self.fed]):
            self.fed += 1
        return super().take()


def db(value: float) -> float:
    return 20 * math.log10(value)


def rms_db(samples: NDArray[np.float32]) -> float:
    return db(math.sqrt(float(np.mean(np.square(samples, dtype=np.float64)))))


def test_a_load_and_a_gain_at_block_1500_change_the_tone_and_the_level_there() -> None:
    inbox: deque[AudioCommand] = deque([Load(1, 0, 1, 0.0), MusicGain(1.0)])
    outbox: deque[AudioEvent] = deque()
    mixer = Mixer([FedAhead()], Splice(0), Levels(0.5), inbox, outbox, {}, *TUNING)
    game = np.zeros((2 * HALF, BLOCK, CHANNELS), np.float32)
    for index in range(2 * HALF):
        if index == HALF:
            inbox.extend([Load(2, 0, 2, 0.0), MusicGain(0.5)])
        game[index] = mixer.render().game
    before, after = game[:HALF, :, 0].ravel(), game[HALF:, :, 0].ravel()
    spectrum = np.abs(np.fft.rfft(after)) * 2 / len(after)
    at_440 = db(float(spectrum[440 * len(after) // RATE]))
    level_before, level_after = rms_db(before), rms_db(after)
    expected = db(PEAK / math.sqrt(2))
    print(f"rms before {level_before:.3f} dBFS, expected {expected:.3f}")
    print(f"rms after {level_after:.3f} dBFS, expected {expected + db(0.5):.3f}")
    print(f"440 Hz after the load {at_440:.1f} dBFS, limit -80")
    print(f"started {list(outbox)}")
    assert abs(level_before - expected) < 0.1
    assert abs(level_after - expected - db(0.5)) < 0.1
    assert at_440 < -80
    assert list(outbox) == [Started(1, 0, 0.0), Started(2, HALF * BLOCK, 0.0)]
