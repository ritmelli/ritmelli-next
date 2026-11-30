from ritmelli.audio import effects
from ritmelli.audio.effects import (
    DeckEnded,
    DeckFailed,
    DeckStarted,
    LoadDeck,
    SetMusicGain,
    StopDeck,
)
from ritmelli.audio.mock import gains, load_deck, set_music_gain, stop_deck, stops
from ritmelli.kernel import Effect, Event
from ritmelli.kernel.effect import executors


def test_the_mock_keeps_the_music_gain_and_emits_nothing() -> None:
    events: list[Event] = []
    set_music_gain(SetMusicGain(0.7), events.append)
    assert (gains, events) == ({"music": 0.7}, [])


def test_the_mock_starts_the_deck_at_its_start_and_fails_a_broken_stream() -> None:
    one = LoadDeck("memory:mock:one", 12.5, False, None)
    broken = LoadDeck("memory:mock:broken", 0.0, False, None)
    events: list[Event] = []
    load_deck(one, events.append)
    load_deck(broken, events.append)
    assert events == [
        DeckStarted(one, 0, 12.5),
        DeckFailed(broken, "mock stream broken"),
    ]


def test_the_mock_keeps_each_stop_of_the_deck_and_emits_nothing() -> None:
    events: list[Event] = []
    stop_deck(StopDeck(lane="deck.load"), events.append)
    assert (stops, events) == ([StopDeck(lane="deck.load")], [])


def test_a_stream_that_ends_ends_at_once_unless_it_repeats() -> None:
    looped = LoadDeck("memory:mock:x:ends", 0.0, True, None)
    once = LoadDeck("memory:mock:x:ends", 0.0, False, None)
    events: list[Event] = []
    load_deck(looped, events.append)
    load_deck(once, events.append)
    assert events == [
        DeckStarted(looped, 0, 0.0),
        DeckStarted(once, 0, 0.0),
        DeckEnded(once, 0, 0.0),
    ]


def test_each_effect_of_the_sound_has_an_executor_in_the_mock() -> None:
    declared = {
        each
        for each in vars(effects).values()
        if isinstance(each, type) and issubclass(each, Effect) and each is not Effect
    }
    assert set(executors("mock", ("ritmelli.audio",))) == declared
