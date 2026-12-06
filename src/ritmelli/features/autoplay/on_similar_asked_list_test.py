from ritmelli.features.autoplay.on_similar_asked import similar_asked
from ritmelli.features.autoplay.on_similar_asked_test import QUEUED
from ritmelli.features.autoplay.state import AutoplayState, SimilarAsked
from ritmelli.features.queue.state import QueueState
from ritmelli.sources.effects import FindAlbumTrack, Hit, Similar


def test_an_ask_for_similar_tracks_brings_a_clip_of_the_list_and_its_lookup() -> None:
    clip = Similar(Hit("youtube:clip0000001", "Clip", 200.0, None, None), "video")
    done = similar_asked(QUEUED.put(AutoplayState(found=(clip,))), SimilarAsked())
    assert done.effects[-1:] == (FindAlbumTrack(clip.hit, "video"),)
    assert [each.ref for each in done.state[QueueState].items] == [clip.hit.ref]
