from ritmelli.audio.effects import DeckFailed, DeckStarted, LoadDeck
from ritmelli.audio.mock import load_deck
from ritmelli.kernel import Event


def test_the_mock_starts_the_deck_at_frame_0_and_fails_a_broken_stream() -> None:
    one, broken = LoadDeck("memory:mock:one"), LoadDeck("memory:mock:broken")
    events: list[Event] = []
    load_deck(one, events.append)
    load_deck(broken, events.append)
    assert events == [DeckStarted(one, 0), DeckFailed(broken, "mock stream broken")]
