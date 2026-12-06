import pytest

from ritmelli.features.autoplay.on_similar_asked import similar_asked
from ritmelli.features.autoplay.state import AutoplayState, SimilarAsked
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.transition.state import NextChanged
from ritmelli.kernel import State
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import FindSimilar

LIVE = "youtube:https://www.youtube.com/live/abcdefghijk?si=deck"
VIDEO = "youtube:abcdefghijk"
DECK = PlaybackState(Track(LIVE, "Live", video="abcdefghijk"), "playing")
TAIL = tuple(
    Entry(f"q{n}", f"youtube:similar{n:04d}", "Similar", 200.0, similar=True)
    for n in range(5)
)
RADIO = FindSimilar(VIDEO, 50, 60.0, 600.0, lane="autoplay.similar")
WAIT = Wait(31.0, lane="autoplay.settle")
STARTED = SimilarAsked(new_track=True, track=LIVE, video=VIDEO)


@pytest.mark.parametrize(
    ("counted", "done"),
    [
        ("youtube:before00001", ((), (RADIO, WAIT), (NextChanged(),))),
        (VIDEO, (TAIL, (), ())),
    ],
)
def test_a_live_link_follows_the_video_its_stream_gave_once_it_starts(
    counted: str, done: tuple[object, ...]
) -> None:
    start = State().put(DECK).put(QueueState(items=TAIL))
    asked = similar_asked(start.put(AutoplayState(counted=counted)), STARTED)
    shown = (asked.state[QueueState].items, asked.effects, asked.events)
    assert (*shown, asked.state[AutoplayState].counted) == (*done, VIDEO)
