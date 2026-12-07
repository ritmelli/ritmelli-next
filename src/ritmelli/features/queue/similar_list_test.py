import pytest

from ritmelli.features.autoplay.state import AlbumTracksAsked, AutoplayState, VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.enqueue import Enqueue
from ritmelli.features.queue.remove import Remove
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State
from ritmelli.sources.effects import FindAlbumTrack, Hit, Similar
from ritmelli.testing import run

DECK = PlaybackState(Track("youtube:deck0000000", "Deck"), "playing")
ENDED = PlaybackState(DECK.track, "ended")
CLIP = Similar(Hit("youtube:clip0000000", "clip", 200.0, None, None), "video")
ASKED = AlbumTracksAsked((FindAlbumTrack(CLIP.hit, "video"),))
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
    assert (after, done.events[-1]) == (["aa", "bb", "cc", "dd", "clip"], ASKED)


@pytest.mark.parametrize(("deck", "asked"), [(DECK, True), (ENDED, False)])
def test_an_entry_queued_asks_the_album_of_a_clip_it_brings_not_of_one_it_drops(
    deck: PlaybackState, asked: bool
) -> None:
    video = Enqueue(youtube_id="abcdefghijk", title="X", duration=200.0)
    assert (ASKED in run(LISTED.put(deck), video).events) is asked
