from dataclasses import replace

from ritmelli.features.autoplay.ops.left_out import left_out
from ritmelli.features.autoplay.ops.order_by_tempo import (
    order_by_tempo,
    order_with_next_hour,
)
from ritmelli.features.autoplay.state import AutoplayState, VideoAlbumTrack, VideoTempo
from ritmelli.features.library.delete import Delete
from ritmelli.features.library.state import LibraryState, Record, Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.ops.add_similar import add_similar
from ritmelli.features.queue.ops.retire import retire
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State
from ritmelli.sources.effects import AlbumTrack, Hit, Similar
from ritmelli.testing import run

ADDED = "2000-01-01T00:00:00"
FILE = Record("r1", "File", 200.0, None, None, None, ADDED)
GONE = Record("r2", "Gone", 200.0, "gone0000001", None, None, ADDED)
VIDEO = "youtube:gone0000001"
NEXT = Track("youtube:next0000001", "Next")
OLD = tuple(f"youtube:{n:011d}" for n in range(2000))


def _deck(ref: str, played: tuple[str, ...] = (), /) -> State:
    shelf = State().put(LibraryState(shelf=(FILE, GONE)))
    deck = PlaybackState(Track(ref, "Deck"), "playing")
    return shelf.put(deck).put(QueueState(played=played))


def test_the_video_of_a_record_deleted_on_the_deck_stays_out_of_the_radio() -> None:
    retired, _ = retire(run(_deck("shelf:r2"), Delete("r2")).state)
    on_next = retired.put(PlaybackState(NEXT, "playing"))
    assert left_out(on_next) == {VIDEO, NEXT.ref}


def test_only_a_record_with_a_video_on_the_deck_joins_the_videos_played() -> None:
    off_deck = run(_deck("shelf:r1", OLD), Delete("r2")).state
    no_video = run(_deck("shelf:r1", OLD), Delete("r1")).state
    on_deck = run(_deck("shelf:r2", OLD), Delete("r2")).state
    again = run(_deck("shelf:r2", (VIDEO,)), Delete("r2")).state
    assert off_deck[QueueState].played == no_video[QueueState].played == OLD
    assert on_deck[QueueState].played == (*OLD[1:], VIDEO)
    assert again[QueueState].played == (VIDEO,)


def test_the_list_drops_the_video_of_a_deleted_record_only_when_it_was_queued() -> None:
    refs = (VIDEO, NEXT.ref, "youtube:last0000001")
    songs = [Similar(Hit(ref, ref, 200.0, None, None), "song") for ref in refs[:2]]
    entries = tuple(Entry(ref, ref, ref, 200.0, similar=True) for ref in refs[:2])
    clips = [f"youtube:clip000000{n}" for n in range(3)]
    albums = [AlbumTrack(ref, ref, None, None, 200.0) for ref in (VIDEO, refs[2])]
    looked = tuple(map(VideoAlbumTrack, clips, [*albums, None]))
    clip = [Similar(Hit(ref, "clip", 200.0, None, None), "video") for ref in clips]
    found = (songs[0], clip[0], songs[1], clip[1])
    start = _deck("shelf:r1").put(AutoplayState(found=found, looked_up=looked))
    mine = (Entry("q0", "shelf:r2", "Gone"), *entries[1:])
    queued = run(start.put(QueueState(items=entries)), Delete("r2")).state
    listed = run(start.put(QueueState(items=entries[1:])), Delete("r2")).state
    by_shelf = run(start.put(QueueState(items=mine)), Delete("r2")).state
    states = (queued, listed, by_shelf)
    queues = [order_with_next_hour(each).state[QueueState] for each in states]
    after = [[each.ref for each in queue.items] for queue in queues]
    assert after == [[*refs[1:]], [*refs], [*refs[1:]]]


def test_the_similar_tracks_climb_from_the_deck_once_its_record_is_deleted() -> None:
    tempo = Tempo(100.0, 100.0)
    bpm = {"far": 140.0, "near": 102.0}
    hits = {name: Hit(f"youtube:{name:0<11}", name, 200.0, None, None) for name in bpm}
    tempos = (VideoTempo(hits[name].ref, Tempo(b, b)) for name, b in bpm.items())
    deck = PlaybackState(Track("shelf:r2", "Gone", tempo=tempo), "playing")
    shelf = LibraryState(shelf=(replace(GONE, tempo=tempo),))
    start = State().put(shelf).put(deck).put(AutoplayState(analyzed=tuple(tempos)))
    left = run(start, Delete("r2")).state
    radio = tuple(Similar(hit, "song") for hit in hits.values())
    found = order_by_tempo(add_similar(left, radio))
    assert [each.title for each in found[QueueState].items] == ["near", "far"]
