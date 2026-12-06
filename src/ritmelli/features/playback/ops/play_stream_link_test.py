import pytest

from ritmelli.audio.effects import LoadDeck
from ritmelli.features.library.state import LibraryState, Record, VideoLoudness
from ritmelli.features.playback.ops.play_stream import play_stream
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import ChannelWanted
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import Resolve, Resolved

LINK = "youtube:https://soundcloud.com/artist/track"
SAVED = Record(
    "1234567890", "Three", None, "1234567890", None, None, "2000-01-01", lufs=-6.0
)
HEARD = (VideoLoudness(LINK, -14.3),)


@pytest.mark.parametrize(
    ("library", "lufs"),
    [
        (LibraryState(shelf=(SAVED,), loudness=HEARD), -6.0),
        (LibraryState(loudness=HEARD), -14.3),
    ],
)
def test_a_link_of_another_site_loads_with_the_loudness_of_its_record_or_of_its_link(
    library: LibraryState, lufs: float
) -> None:
    state = State().put(library).put(PlaybackState(Track(LINK, "Three"), "loading"))
    found = Resolved(Resolve(LINK, lane="deck.load"), "https://e.com/3", "1234567890")
    tag = "youtube:1234567890"
    load_deck = LoadDeck(found.stream, 0.0, False, lufs, tag, lane="deck.load")
    assert play_stream(state, found) == Outcome(state, reply_on=load_deck)


@pytest.mark.parametrize(
    ("ref", "channel", "wanted"),
    [(LINK, "Artist", ()), ("youtube:abcdefghijk", None, (ChannelWanted(),))],
)
def test_a_pasted_link_plays_with_the_title_and_length_of_its_stream_and_its_channel(
    ref: str, channel: str | None, wanted: tuple[ChannelWanted, ...]
) -> None:
    state = State().put(PlaybackState(Track(ref, ref.partition(":")[2]), "loading"))
    found = Resolved(Resolve(ref), "https://e.com/3", None, 213.0, "Three", channel)
    told = PlaybackState(Track(ref, "Three", 213.0, channel), "loading")
    load_deck = LoadDeck(found.stream, 0.0, False, None, lane="deck.load")
    assert play_stream(state, found) == Outcome(
        state.put(told), events=wanted, reply_on=load_deck
    )
