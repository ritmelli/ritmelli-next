from ritmelli.features.autoplay.ops.left_out import left_out
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import State

LIVE = "youtube:https://www.youtube.com/live/abcdefghijk?si=share"


def test_a_live_link_on_the_deck_leaves_out_the_video_its_stream_gave() -> None:
    deck = Track(LIVE, "Deck", video="abcdefghijk")
    start = State().put(PlaybackState(deck, "playing"))
    assert "youtube:abcdefghijk" in left_out(start)
