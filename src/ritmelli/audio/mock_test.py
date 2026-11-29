from ritmelli.audio.effects import DeckFailed, DeckStarted, LoadDeck, SetMusicGain
from ritmelli.audio.mock import gains, load_deck, set_music_gain
from ritmelli.kernel import Event


def test_the_mock_keeps_the_music_gain_and_emits_nothing() -> None:
    events: list[Event] = []
    set_music_gain(SetMusicGain(0.7), events.append)
    assert (gains, events) == ({"music": 0.7}, [])


def test_the_mock_starts_the_deck_at_frame_0_and_fails_a_broken_stream() -> None:
    one, broken = LoadDeck("memory:mock:one"), LoadDeck("memory:mock:broken")
    events: list[Event] = []
    load_deck(one, events.append)
    load_deck(broken, events.append)
    assert events == [DeckStarted(one, 0), DeckFailed(broken, "mock stream broken")]
