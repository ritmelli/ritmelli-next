from ritmelli.features.autoplay.state import AlbumTracksAsked, AutoplayState
from ritmelli.features.library.delete import Delete
from ritmelli.features.library.delete_order_test import SHELF
from ritmelli.sources.effects import FindAlbumTrack, Hit, Similar
from ritmelli.testing import run


def test_a_delete_brings_a_clip_of_the_list_and_asks_its_album_track() -> None:
    clip = Similar(Hit("youtube:clip0000003", "Clip", 200.0, None, None), "video")
    done = run(SHELF.put(AutoplayState(found=(clip,))), Delete("r1"))
    assert done.events[-1] == AlbumTracksAsked((FindAlbumTrack(clip.hit, "video"),))
