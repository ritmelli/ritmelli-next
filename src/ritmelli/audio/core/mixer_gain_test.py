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
    AudioCommand,
    AudioEvent,
    AutoGain,
    DeckGain,
    Load,
    Measured,
    MusicGain,
)


class Rig:
    def __init__(self, *commands: AudioCommand) -> None:
        self.deck, self.outbox = Deck(2), deque[AudioEvent]()
        self.inbox = deque[AudioCommand]([MusicGain(1.0), *commands])
        self.mixer = Mixer(
            [self.deck],
            Splice(0),
            Levels(0.5),
            self.inbox,
            self.outbox,
            {},
            *TUNING,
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


def test_a_guess_after_a_deck_gain_or_a_whole_measure_keeps_the_goal() -> None:
    rig = Rig()
    rig.load(1, DeckGain(0, -3.0))
    rig.deck.measured(1, -40.0, 9.0, False)
    kept = rig.db(2)
    rig.deck.measured(1, -14.0, 3.0, True)
    assert (kept, rig.db(2)) == ([-3, -3], [-3, -2.94])
    rig.load(2)
    rig.deck.measured(2, -8.0, -3.0, True)
    rig.play(1, 0.25)
    rig.deck.measured(2, -40.0, 9.0, False)
    assert rig.db(2) == [-3, -3]
    measured = [event for event in rig.outbox if isinstance(event, Measured)]
    assert measured == [
        Measured(1, -40.0, False),
        Measured(1, -14.0, True),
        Measured(2, -8.0, True),
        Measured(2, -40.0, False),
    ]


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
