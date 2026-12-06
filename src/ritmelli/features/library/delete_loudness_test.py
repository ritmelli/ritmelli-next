from ritmelli.audio.effects import LoadDeck
from ritmelli.features.library.delete import Delete
from ritmelli.features.library.state import LibraryState, Record, VideoLoudness
from ritmelli.features.playback.ops.play_stream import play_stream
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import Resolve, Resolved
from ritmelli.storage.effects import DeleteAudio, SaveLoudness, SaveShelf
from ritmelli.testing import run

ADDED = "2000-01-01T00:00:00"
ONE = Record("r1", "One", 200.0, None, None, None, ADDED, lufs=-7.0)
TWO = Record("r2", "Two", 180.0, "dQw4w9WgXcQ", None, None, ADDED, lufs=-9.46)
VIDEO = "youtube:dQw4w9WgXcQ"
OTHER = VideoLoudness("youtube:zyxwvutsrqp", -12.0)
START = State().put(LibraryState(shelf=(ONE, TWO), loudness=(OTHER,)))
STREAM = Resolved(Resolve(VIDEO, lane="deck.load"), "https://e.com/2")


def test_the_video_of_a_deleted_record_loads_with_its_rounded_loudness() -> None:
    deleted = run(START, Delete("r2"))
    deck = deleted.state.put(PlaybackState(Track(VIDEO, "Two"), "loading"))
    load_deck = LoadDeck(STREAM.stream, 0.0, False, -9.5, lane="deck.load")
    assert play_stream(deck, STREAM) == Outcome(deck, reply_on=load_deck)
    loudness = SaveLoudness((OTHER, VideoLoudness(VIDEO, -9.5)))
    assert deleted.effects == (SaveShelf((ONE,)), DeleteAudio("r2", False), loudness)


def test_a_record_with_no_youtube_video_leaves_no_loudness() -> None:
    deleted = run(START, Delete("r1"))
    assert deleted.effects == (SaveShelf((TWO,)), DeleteAudio("r1", False))
