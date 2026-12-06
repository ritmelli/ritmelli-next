import pytest

from ritmelli.audio.effects import LoadDeck
from ritmelli.features.library.state import LibraryState, Record, VideoLoudness
from ritmelli.features.playback.ops.play_stream import play_stream
from ritmelli.features.playback.state import Anchor, PlaybackState, Track
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import Resolve, Resolved
from ritmelli.storage.effects import AudioFound, FindAudio

RESOLVED = Resolved(Resolve("mock:one", lane="deck.load"), "memory:mock:one")
ONE = Record(
    "r1", "One", 200.0, "dQw4w9WgXcQ", None, None, "2000-01-01T00:00:00", lufs=-9.5
)
KEPT = (VideoLoudness("youtube:zyxwvutsrqp", -7.1),)
FILE = AudioFound(FindAudio("r1"), "library/one.webm")
STREAM = Resolved(Resolve("youtube:zyxwvutsrqp", lane="deck.load"), "https://e.com/2")
LINK = "youtube:https://soundcloud.com/artist/track"
SAVED = Record(
    "1234567890", "Three", None, "1234567890", None, None, "2000-01-01", lufs=-6.0
)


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
    ("track", "found", "lufs"),
    [
        (Track("shelf:r1", "One"), FILE, -9.5),
        (Track("youtube:zyxwvutsrqp", "Other"), STREAM, -7.1),
        (None, RESOLVED, None),
    ],
)
def test_the_deck_loads_with_the_loudness_of_its_record_or_of_its_video(
    track: Track | None, found: Resolved | AudioFound, lufs: float | None
) -> None:
    library = LibraryState(shelf=(ONE,), loudness=KEPT)
    state = State().put(library).put(PlaybackState(track, "loading"))
    load_deck = LoadDeck(found.stream, 0.0, False, lufs, lane="deck.load")
    assert play_stream(state, found) == Outcome(state, reply_on=load_deck)


def test_a_link_of_another_site_loads_with_the_loudness_of_its_record() -> None:
    deck = PlaybackState(Track(LINK, "Three"), "loading")
    state = State().put(LibraryState(shelf=(ONE, SAVED))).put(deck)
    found = Resolved(Resolve(LINK, lane="deck.load"), "https://e.com/3", "1234567890")
    tag = "youtube:1234567890"
    load_deck = LoadDeck(found.stream, 0.0, False, -6.0, tag, lane="deck.load")
    assert play_stream(state, found) == Outcome(state, reply_on=load_deck)
