from ritmelli.features.autoplay.ops.left_out import left_out
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State

LIVE = "youtube:https://www.youtube.com/live/{}?si=share"


def test_a_live_link_on_the_deck_or_next_leaves_out_the_video_its_stream_gave() -> None:
    deck = Track(LIVE.format("abcdefghijk"), "Deck", video="abcdefghijk")
    after = Entry("q1", LIVE.format("bcdefghijkl"), "Next", video="bcdefghijkl")
    start = State().put(PlaybackState(deck, "playing")).put(QueueState(items=(after,)))
    videos = {"youtube:abcdefghijk", "youtube:bcdefghijkl"}
    assert videos <= left_out(start)
