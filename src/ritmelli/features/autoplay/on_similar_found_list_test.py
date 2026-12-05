from ritmelli.features.autoplay.on_similar_found import similar_found
from ritmelli.features.autoplay.state import AutoplayState, VideoAlbumTrack
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State
from ritmelli.sources.effects import AlbumTrack, FindSimilar, Hit, Similar, SimilarFound

ASKED = FindSimilar("youtube:seed0000000", 50, 60.0, 600.0, lane="autoplay.similar")


def similar(name: str, kind: str = "song", /) -> Similar:
    return Similar(Hit(f"youtube:{name:0>11}", name, 200.0, None, None), kind)


def entry(qid: str, name: str, /) -> Entry:
    return Entry(qid, f"youtube:{name:0>11}", name, 200.0, similar=True)


def test_the_entries_of_an_older_list_go_first_in_the_new_one_in_its_order() -> None:
    older = (similar("a"), similar("c", "video"), similar("b", "video"), similar("x"))
    looked_up = tuple(
        VideoAlbumTrack(f"youtube:{name:0>11}", AlbumTrack(album, name, None, None, 1))
        for name, album in (("c", "youtube:album00000c"), ("b", "youtube:album00000b"))
    )
    swapped = Entry("q2", "youtube:album00000c", "c", similar=True)
    items = (entry("q1", "b"), swapped, entry("q3", "a"))
    queue = QueueState(items=items, played=("youtube:album00000b",), next_qid=4)
    start = State().put(queue).put(AutoplayState(found=older, looked_up=looked_up))
    answer = SimilarFound(ASKED, (similar("a"), similar("n1"), similar("n2")))
    after = similar_found(start, answer).state
    assert after[AutoplayState].found == (*older[:3], *answer.tracks[1:])
    assert [e.qid for e in after[QueueState].items] == ["q3", "q2", "q1", "q4", "q5"]


def test_an_answer_for_a_video_the_deck_left_for_a_chosen_one_is_dropped() -> None:
    answer = SimilarFound(ASKED, (similar("new"),))
    video = State().put(PlaybackState(Track("youtube:chosen00001", "Chosen")))
    record = State().put(PlaybackState(Track("shelf:r9", "Record")))
    listed = video.put(AutoplayState(found=(similar("old"),)))
    after = [similar_found(each, answer).state for each in (video, listed, record)]
    assert [len(each[QueueState].items) for each in after] == [0, 1, 1]
