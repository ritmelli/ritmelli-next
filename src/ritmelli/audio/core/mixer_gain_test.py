import math
from collections import deque

import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.core.deck import Deck
from ritmelli.audio.core.meters import Levels
from ritmelli.audio.core.mixer import Mixer
from ritmelli.audio.messages import (
    BLOCK,
    CHANNELS,
    AudioCommand,
    AudioEvent,
    AutoGain,
    DeckGain,
    Load,
    MusicGain,
)


class Rig:
    def __init__(self, *commands: AudioCommand) -> None:
        self.deck = Deck(2)
        self.inbox = deque[AudioCommand]([MusicGain(1.0), *commands])
        self.mixer = Mixer(
            [self.deck], Levels(0.5), self.inbox, deque[AudioEvent](), 6.0, 96, 0.15
        )

    def load(self, token: int, *commands: AudioCommand) -> None:
        self.inbox.extend([Load(token, 0, token, 0.0), *commands])
        self.mixer.render()

    def play(self, blocks: int, value: float, *commands: AudioCommand):
        self.inbox.extend(commands)
        heard: list[NDArray[np.float32]] = []
        for _ in range(blocks):
            music = np.full((BLOCK, CHANNELS), value, np.float32)
            assert self.deck.put(self.deck.generation, music)
            heard.append(self.mixer.render().game[:, 0].copy())
        return heard

    def db(self, blocks: int, *commands: AudioCommand) -> list[float]:
        return [db(block[96]) for block in self.play(blocks, 0.25, *commands)]


def db(sample: np.float32) -> float:
    return round(20 * math.log10(sample / 0.25), 4)


def test_a_deck_gain_moves_the_gain_6_db_a_second_from_frame_to_frame() -> None:
    rig = Rig()
    rig.load(1)
    rig.play(1, 0.25)
    heard = rig.play(102, 0.25, DeckGain(0, 6.0))
    first = [db(block[96]) for block in heard]
    assert (first[:3], first[50], first[100:]) == ([0, 0.06, 0.12], 3, [6, 6])
    assert db(heard[1][95]) == 0.06


def test_a_load_with_no_measure_plays_at_0_db_and_a_gain_before_it_at_once() -> None:
    rig = Rig()
    rig.load(1, DeckGain(0, -6.0))
    assert rig.db(2) == [-6, -6]
    rig.load(2)
    assert rig.db(2) == [0, 0]


def test_a_measure_of_the_feeder_moves_the_gain_to_its_own() -> None:
    rig = Rig()
    rig.load(1)
    rig.play(1, 0.25)
    rig.deck.measured(1, -8.0, -3.0, False)
    assert rig.db(51)[::50] == [0, -3]


def test_auto_gain_off_aims_at_0_db_and_on_aims_back_from_either_state() -> None:
    rig = Rig()
    rig.load(1, DeckGain(0, 0.12))
    steps = [AutoGain(True), AutoGain(False), AutoGain(False), AutoGain(True)]
    assert [rig.db(2, step) for step in steps] == [
        [0.12, 0.12],
        [0.12, 0.06],
        [0, 0],
        [0, 0.06],
    ]


def test_a_deck_gain_with_no_load_is_dropped() -> None:
    rig = Rig(DeckGain(0, 6.0))
    rig.mixer.render()
    rig.load(1)
    assert rig.db(1) == [0]


def test_the_limiter_cuts_only_what_the_gain_lifts_past_0_dbfs() -> None:
    rig = Rig(MusicGain(0.5))
    rig.load(1, DeckGain(0, 6.0))
    lifted = rig.play(3, 0.75)
    rig.load(2)
    loud = rig.play(3, 1.5)
    assert [float(lifted[2].max()), float(loud[2].max())] == [0.5, 0.75]
