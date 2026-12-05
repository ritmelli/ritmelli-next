import math
from collections import deque
from functools import partial
from typing import override

import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio import run
from ritmelli.audio.core.deck import Deck
from ritmelli.audio.core.meters import Levels
from ritmelli.audio.core.mixer import Mixer
from ritmelli.audio.core.mixer_test import TUNING
from ritmelli.audio.core.splice import Splice
from ritmelli.audio.effects import (
    DeckEnded,
    DeckStarted,
    GainAimed,
    LoadDeck,
    LoudnessMeasured,
    PrepareTransition,
    SeekDeck,
    SwapStream,
)
from ritmelli.audio.feeder import Feed, Feeder
from ritmelli.audio.feeder_keep_test import Polls
from ritmelli.audio.feeder_swap_test import Clicks, full
from ritmelli.audio.feeder_test import Tape, feeding, music
from ritmelli.audio.lap_test import no_dll
from ritmelli.audio.messages import (
    AudioCommand,
    AudioEvent,
    DeckGain,
    Jump,
    Load,
    Released,
    Started,
)
from ritmelli.audio.run_test import Recorded, attached
from ritmelli.audio.run_test import detached as detached
from ritmelli.audio.sound import Sound
from ritmelli.audio.sound_test import Heard, Realtime, drawer
from ritmelli.kernel import Event

NEXT = LoadDeck("b.wav", 0.0, False, -16.0)


class Taken(Deck):
    def __init__(self, capacity: int) -> None:
        super().__init__(capacity)
        self.taken: list[float] = []

    @override
    def take(self) -> NDArray[np.float32] | None:
        block = super().take()
        if block is not None:
            self.taken.append(float(block[0, 0]))
        return block


class Mixed(Recorded):
    def __init__(self, clicks: Clicks) -> None:
        super().__init__()
        self.deck = Taken(4)
        self.inbox, self.outbox = deque[AudioCommand](), deque[AudioEvent]()
        levels = Levels(0.5)
        self.mixer = Mixer(
            [self.deck], Splice(0), levels, self.inbox, self.outbox, {}, *TUNING
        )
        self.feeder = Feeder(self.deck, clicks, 4, 4)
        self.posted: list[Event] = []
        run.attach(self, self.posted.append, self.measure)

    @override
    def send(self, command: AudioCommand) -> None:
        self.inbox.append(command)

    @override
    def feed(self, deck: int, feed: Feed) -> None:
        self.feeder.ask(feed)

    @override
    def swap(self, deck: int, feed: Feed, before: float) -> None:
        self.feeder.swap(feed, before)

    def turn(self) -> None:
        self.mixer.render()
        while self.outbox:
            run.on_event(self.outbox.popleft())


@pytest.mark.parametrize(("second", "first"), [(59.95, 5994), (59.96, 5993)])
def test_a_swap_at_60_s_plays_on_from_the_frame_after_the_stream_with_no_start(
    monkeypatch: pytest.MonkeyPatch, second: float, first: int
) -> None:
    polls, clicks, load = Polls(monkeypatch), Clicks(6010), round(second * 100)
    mixed = Mixed(clicks)
    with feeding(mixed.feeder):
        run.load_deck(LoadDeck("https://a", second, False, -11.0), mixed.posted.append)
        mixed.turn()
        while len(mixed.deck.taken) < 4:
            assert polls.until(partial(full, mixed.deck))
            mixed.turn()
        assert polls.until(partial(full, mixed.deck)) and polls.passed(1)
        run.swap_stream(SwapStream("a.webm", None), mixed.posted.append)
        while not mixed.deck.ended:
            assert polls.until(lambda: mixed.deck.space() < 4 or mixed.deck.ended)
            mixed.turn()
        mixed.turn()
    assert list(map(type, mixed.posted)) == [DeckStarted, GainAimed, DeckEnded]
    assert mixed.deck.taken == list(range(first, 6010))
    assert clicks.opened == [("https://a", load), ("a.webm", load - 91)]


def test_a_swap_names_its_last_second_and_the_next_seek_opens_the_new_stream() -> None:
    sound, posted = attached()
    run.swap_stream(SwapStream("a.webm", 100.0), posted.append)
    run.load_deck(LoadDeck("https://a", 0.0, False, None), posted.append)
    run.swap_stream(SwapStream("a.webm", 100.0), posted.append)
    run.swap_stream(SwapStream("b.webm", None), posted.append)
    run.seek_deck(SeekDeck(30.0), posted.append)
    assert sound.calls[3:] == [
        (Feed(1, "a.webm", 0.0, False, False), 98.0),
        (Feed(1, "b.webm", 0.0, False, False), math.inf),
        Feed(2, "b.webm", 30.0, False, False),
        Jump(token=2, deck=0, generation=2, seconds=30.0),
    ]
    assert (sound.decks, posted) == ([0, 0, 0, 0], [])


def test_a_swap_from_a_stream_with_no_loudness_measures_the_file_then_plans() -> None:
    sound, posted = attached()
    run.load_deck(stream := LoadDeck("https://a", 0.0, False, None), posted.append)
    run.on_event(Started(1, 0, 0.0))
    run.swap_stream(SwapStream("a.webm", None), posted.append)
    run.prepare_transition(PrepareTransition(NEXT), posted.append)
    waited = len(sound.dones)
    sound.calls.clear()
    sound.asked[0][1](-14.0)
    planned = (Feed(2, "b.wav", 0.0, False, False), (-14.0, -16.0))
    measured = [LoudnessMeasured(stream, -14.0), GainAimed(stream, 3.0)]
    assert ([s for s, _ in sound.asked], waited) == (["a.webm"], 0)
    assert sound.calls == [DeckGain(0, 3.0), planned]
    assert posted == [DeckStarted(stream, 0, 0.0), *measured]


def test_a_swap_measures_no_record_with_a_loudness_and_no_stream() -> None:
    sound, posted = attached()
    run.load_deck(LoadDeck("https://a", 0.0, False, -12.0), posted.append)
    run.swap_stream(SwapStream("https://b", None), posted.append)
    run.swap_stream(SwapStream("a.webm", None), posted.append)
    run.load_deck(LoadDeck("https://c", 0.0, False, None), posted.append)
    run.swap_stream(SwapStream("https://d", None), posted.append)
    assert sound.calls[4:6] == [
        (Feed(1, "https://b", 0.0, False, False), math.inf),
        (Feed(1, "a.webm", 0.0, False, False), math.inf),
    ]
    assert sound.calls[-1] == (Feed(2, "https://d", 0.0, True, False), math.inf)
    assert (sound.asked, posted) == ([], [])


def test_after_a_swap_the_deck_lets_go_of_the_stream_and_holds_the_file() -> None:
    stream, heard = Tape(music(0.0, 1.0, 2.0, 3.0, 4.0), None), Heard()
    clicks = Clicks(5, {"https://a": stream})
    sound = Sound(
        lambda: None, no_dll, clicks, drawer(), 12000, Realtime(), heard, None, None
    )
    sound.start()
    sound.feed(0, Feed(1, "https://a", 0.0, False, True))
    assert stream.reading.wait(1)
    sound.swap(0, Feed(1, "a.webm", 0.0, False, True), math.inf)
    sound.send(Load(7, 0, 1, 0.0))
    assert clicks.wait(3)
    sound.feed(1, Feed(1, "c.webm", 0.0, False, False))
    sound.halt(1)
    assert heard.wait(Released, 2)
    sound.stop()
    released = [event for event, _ in heard if isinstance(event, Released)]
    assert released[:2] == [Released("https://a"), Released("c.webm")]
