from ritmelli.features.autoplay.ops.order_by_tempo import order_by_tempo
from ritmelli.features.autoplay.state import (
    AlbumTracksAsked,
    AutoplayState,
    VideoAlbumTrack,
)
from ritmelli.features.library.delete import Delete
from ritmelli.features.library.delete_order_test import SHELF, VIDEO
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.sources.effects import AlbumTrack, FindAlbumTrack, Hit, Similar
from ritmelli.testing import run


def test_the_list_drops_the_video_of_a_deleted_record_only_when_it_was_queued() -> None:
    refs = (VIDEO, "youtube:next0000001", "youtube:last0000001")
    songs = [Similar(Hit(ref, ref, 200.0, None, None), "song") for ref in refs[:2]]
    entries = tuple(Entry(ref, ref, ref, 200.0, similar=True) for ref in refs[:2])
    clips = [f"youtube:clip000000{n}" for n in range(3)]
    albums = [AlbumTrack(ref, ref, None, None, 200.0) for ref in (VIDEO, refs[2])]
    looked = tuple(map(VideoAlbumTrack, clips, [*albums, None]))
    clip = [Similar(Hit(ref, "clip", 200.0, None, None), "video") for ref in clips]
    found = (songs[0], clip[0], songs[1], clip[1])
    start = SHELF.put(AutoplayState(found=found, looked_up=looked))
    mine = (Entry("q0", "shelf:r2", "Gone"), *entries[1:])
    queued = run(start.put(QueueState(items=entries)), Delete("r2")).state
    listed = run(start.put(QueueState(items=entries[1:])), Delete("r2")).state
    by_shelf = run(start.put(QueueState(items=mine)), Delete("r2")).state
    states = (queued, listed, by_shelf)
    queues = [order_by_tempo(each).state[QueueState] for each in states]
    after = [[each.ref for each in queue.items] for queue in queues]
    assert after == [[*refs[1:]], [*refs], [*refs[1:]]]


def test_a_delete_brings_a_clip_of_the_list_and_asks_its_album_track() -> None:
    clip = Similar(Hit("youtube:clip0000003", "Clip", 200.0, None, None), "video")
    done = run(SHELF.put(AutoplayState(found=(clip,))), Delete("r1"))
    assert done.events[-1] == AlbumTracksAsked((FindAlbumTrack(clip.hit, "video"),))
