import pytest

from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.enqueue import Enqueue
from ritmelli.features.queue.remove import Remove
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State
from ritmelli.sources.effects import FindAlbumTrack, Hit, Similar
from ritmelli.testing import run

DECK = PlaybackState(Track("youtube:deck0000000", "Deck"), "playing")
CLIP = Similar(Hit("youtube:clip0000000", "clip", 200.0, None, None), "video")
ASKED = (FindAlbumTrack(CLIP.hit, "video"),)
LISTED = State().put(DECK).put(AutoplayState(found=(CLIP,)))


def listed(name: str, /) -> Similar:
    return Similar(Hit(f"youtube:{name:0<11}", name, 200.0, None, None), "song")


def test_a_removed_similar_entry_brings_the_one_that_fits_from_the_next_hour() -> None:
    bpms = {"aa": 101.0, "bb": 102.0, "cc": 103.0, "dd": 104.0, "ee": 105.0}
    found = (*map(listed, bpms), CLIP, listed("far"))
    bpms |= {"clip": 106.0, "far": 160.0, "deck": 100.0}
    rows = tuple(VideoTempo(f"youtube:{n:0<11}", Tempo(b, b)) for n, b in bpms.items())
    items = tuple(
        Entry(f"q{n}", each.hit.ref, each.hit.title, 200.0, similar=True)
        for n, each in enumerate(found[:5])
    )
    start = LISTED.put(QueueState(items, next_qid=5))
    done = run(start.put(AutoplayState(found=found, analyzed=rows)), Remove("q4"))
    after = [each.title for each in done.state[QueueState].items]
    assert (after, done.effects) == (["aa", "bb", "cc", "dd", "clip"], ASKED)


@pytest.mark.parametrize("deck", [DECK, PlaybackState(DECK.track, "ended")])
def test_an_entry_queued_brings_a_clip_of_the_list_and_asks_its_album_track(
    deck: PlaybackState,
) -> None:
    video = Enqueue(youtube_id="abcdefghijk", title="X", duration=200.0)
    assert run(LISTED.put(deck), video).effects[-1:] == ASKED
