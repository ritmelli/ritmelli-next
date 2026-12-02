import pytest

from ritmelli.audio.effects import LoadDeck
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.playback.ops.play_stream import play_stream
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import Resolve, Resolved
from ritmelli.storage.effects import AudioFound, FindAudio

RESOLVED = Resolved(Resolve("mock:one", lane="deck.load"), "memory:mock:one")
ONE = Record(
    "r1", "One", 200.0, "dQw4w9WgXcQ", None, None, "2000-01-01T00:00:00", lufs=-9.5
)
TWO = Record("r2", "Two", 180.0, None, None, None, "2000-01-01T00:00:00")
VIDEO = Resolve("youtube:dQw4w9WgXcQ", lane="deck.load")


def test_play_stream_loads_from_the_anchor_with_repeat_in_the_deck_lane() -> None:
    one = Track("mock:one", "One")
    state = State().put(
        PlaybackState(one, "loading", repeat=True, anchor=Anchor(0, 30.0))
    )
    load_deck = LoadDeck("memory:mock:one", 30.0, True, None, lane="deck.load")
    assert play_stream(state, RESOLVED) == Outcome(state, reply_on=load_deck)


def test_a_deck_with_no_anchor_loads_the_stream_from_second_0() -> None:
    state = State().put(PlaybackState(Track("mock:one", "One"), "loading"))
    deck = LoadDeck("memory:mock:one", 0.0, False, None, lane="deck.load")
    assert play_stream(state, RESOLVED) == Outcome(state, reply_on=deck)


@pytest.mark.parametrize(
    ("ref", "found", "lufs"),
    [
        ("shelf:r1", AudioFound(FindAudio("r1"), "library/one.webm"), -9.5),
        ("youtube:dQw4w9WgXcQ", Resolved(VIDEO, "https://example.com/one"), -9.5),
        ("shelf:r2", AudioFound(FindAudio("r2"), "library/two.webm"), None),
    ],
)
def test_the_deck_loads_with_the_loudness_kept_on_its_record(
    ref: str, found: Resolved | AudioFound, lufs: float | None
) -> None:
    deck = PlaybackState(Track(ref, "One"), "loading")
    state = State().put(LibraryState(shelf=(ONE, TWO))).put(deck)
    load_deck = LoadDeck(found.stream, 0.0, False, lufs, lane="deck.load")
    assert play_stream(state, found) == Outcome(state, reply_on=load_deck)
