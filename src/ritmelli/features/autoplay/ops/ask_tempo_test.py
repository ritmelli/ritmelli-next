from dataclasses import replace

import pytest

from ritmelli.features.autoplay.ops.ask_tempo import ask_tempo
from ritmelli.features.autoplay.state import AutoplayState, VideoAlbumTrack, VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import Hit, Resolve, Similar

DECK = PlaybackState(Track("youtube:deck0000001", "Deck", 240.0), "playing")
CHOSEN = Entry("q1", "youtube:chosen00001", "Chosen", 200.0)
FIRST = Entry("q2", "youtube:clip0000001", "One", 210.0, similar=True, kind="video")
SECOND = Entry("q3", "youtube:clip0000002", "Two", 220.0, similar=True, kind="video")
SONG = Entry("q4", "youtube:song0000001", "Song", 230.0, similar=True, kind="song")
QUEUE = QueueState(items=(CHOSEN, FIRST, SECOND, SONG))
DECK_DONE = (VideoTempo("youtube:deck0000001", Tempo(120.0, None)),)
FIRST_DONE = (
    *DECK_DONE,
    VideoTempo(CHOSEN.ref, Tempo(121.0, None)),
    VideoTempo(FIRST.ref, Tempo(122.0, None)),
)
FIRST_ANSWERED = (VideoAlbumTrack(FIRST.ref, None),)
SECOND_FAILED = (Similar(Hit(SECOND.ref, "Two", 220.0, None, None), "video"),)
BOTH_ANSWERED = (*FIRST_ANSWERED, VideoAlbumTrack(SECOND.ref, None))


@pytest.mark.parametrize(
    ("autoplay", "asked"),
    [
        (AutoplayState(analyzed=FIRST_DONE, looked_up=FIRST_ANSWERED), SONG.ref),
        (
            AutoplayState(
                analyzed=FIRST_DONE,
                looked_up=FIRST_ANSWERED,
                failed_lookups=SECOND_FAILED,
            ),
            SECOND.ref,
        ),
        (AutoplayState(analyzed=FIRST_DONE, looked_up=BOTH_ANSWERED), SECOND.ref),
        (AutoplayState(analyzed=DECK_DONE, looked_up=FIRST_ANSWERED), CHOSEN.ref),
    ],
)
def test_the_chain_skips_a_similar_clip_whose_album_lookup_has_not_answered(
    autoplay: AutoplayState, asked: str
) -> None:
    settled = replace(autoplay, settled=True)
    start = State().put(DECK).put(QUEUE).put(settled)
    after = start.put(replace(settled, analyzing=asked))
    resolve = Resolve(asked, lane="autoplay.tempo")
    assert ask_tempo(start) == Outcome(after, effects=(resolve,))
