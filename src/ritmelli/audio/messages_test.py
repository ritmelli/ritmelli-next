from collections import deque

import numpy as np

from ritmelli.audio.core.deck import Deck
from ritmelli.audio.core.meters import Levels
from ritmelli.audio.core.mixer import Mixer
from ritmelli.audio.messages import (
    AudioCommand,
    AudioEvent,
    Ended,
    Failed,
    Load,
    Loop,
    MusicGain,
    Started,
    Unload,
)


def mixed(
    deck: Deck, *commands: AudioCommand
) -> tuple[Mixer, deque[AudioCommand], deque[AudioEvent]]:
    inbox: deque[AudioCommand] = deque(commands)
    outbox: deque[AudioEvent] = deque()
    return Mixer([deck], Levels(0.5), inbox, outbox), inbox, outbox


def test_a_hundred_blocks_of_480_by_2_from_second_0_reach_second_1() -> None:
    deck = Deck(100)
    deck.switch(1, 0.0)
    assert all(deck.put(1, np.ones((480, 2), np.float32)) for _ in range(100))
    taken = [deck.take() for _ in range(100)]
    assert {None if b is None else b.shape for b in taken} == {(480, 2)}
    assert deck.seconds == 1.0


def test_a_load_and_a_gain_by_name_give_started_then_ended_by_name() -> None:
    deck = Deck(2)
    load = Load(token=7, deck=0, generation=3, seconds=1.5)
    mixer, _, outbox = mixed(deck, load, MusicGain(level=0.5))
    mixer.render()
    assert deck.put(3, np.ones((480, 2), np.float32))
    deck.end(3, 480)
    assert float(mixer.render().game[0, 0]) == 0.5
    mixer.render()
    started, ended = outbox
    assert isinstance(started, Started) and isinstance(ended, Ended)
    assert (started.token, started.frame, started.seconds) == (7, 480, 1.5)
    assert (ended.token, ended.frame, ended.seconds) == (7, 960, 1.51)


def test_a_failed_load_gives_its_reason_and_an_unload_by_name_silences() -> None:
    deck = Deck(2)
    load = Load(token=8, deck=0, generation=1, seconds=0.0)
    mixer, inbox, outbox = mixed(deck, load, MusicGain(level=1.0))
    deck.fail(1, "the stream gave no audio")
    mixer.render()
    (failed,) = outbox
    assert isinstance(failed, Failed)
    assert (failed.token, failed.reason) == (8, "the stream gave no audio")
    inbox.append(Load(token=9, deck=0, generation=2, seconds=0.0))
    mixer.render()
    assert deck.put(2, np.ones((480, 2), np.float32))
    inbox.append(Unload(token=10, deck=0))
    assert not mixer.render().game.any()


def test_a_loop_by_name_keeps_the_end_from_saying_ended() -> None:
    deck = Deck(2)
    load = Load(token=11, deck=0, generation=1, seconds=0.0)
    mixer, _, outbox = mixed(deck, load, Loop(on=True))
    mixer.render()
    assert deck.put(1, np.ones((480, 2), np.float32))
    deck.end(1, 480)
    mixer.render()
    mixer.render()
    assert list(outbox) == [Started(token=11, frame=480, seconds=0.0)]
