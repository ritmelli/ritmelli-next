from dataclasses import replace

from ritmelli.features.autoplay.on_similar_found import similar_found
from ritmelli.features.autoplay.on_similar_found_test import ASKED, MINE, entry, similar
from ritmelli.features.autoplay.state import AutoplayState, VideoAlbumTrack, VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState, SimilarOrderedAfterEnd
from ritmelli.features.transition.state import NextChanged
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import (
    AlbumTrack,
    FindAlbumTrack,
    Hit,
    Resolve,
    Similar,
    SimilarFound,
)


def test_after_the_measures_a_song_is_measured_and_a_clip_waits_its_album() -> None:
    deck = PlaybackState(Track("mock:deck", "Deck"), "playing")
    queue = QueueState(items=(MINE,), next_qid=5)
    start = State().put(deck).put(queue).put(AutoplayState(settled=True))
    added = entry("q5", "fits0000001")
    filled = start.put(QueueState(items=(MINE, added), next_qid=6))
    found = SimilarFound(ASKED, (similar("fits0000001"),))
    measuring = AutoplayState(
        found=found.tracks, analyzing=added.ref, analyzing_duration=200.0, settled=True
    )
    after = filled.put(measuring)
    resolve = Resolve(added.ref, lane="autoplay.tempo")
    assert similar_found(start, found) == Outcome(after, effects=(resolve,))
    clip = similar("fits0000001", "video")
    asked = (FindAlbumTrack(clip.hit, "video"),)
    clips = SimilarFound(ASKED, (clip,))
    video = entry("q5", "fits0000001", "video")
    listed = start.put(AutoplayState(found=clips.tracks, settled=True))
    queued = listed.put(QueueState(items=(MINE, video), next_qid=6))
    assert similar_found(start, clips) == Outcome(queued, effects=asked)
    both = SimilarFound(ASKED, (clip, similar("fits0000002")))
    assert similar_found(start, both).effects == asked
    song_first = SimilarFound(ASKED, both.tracks[::-1])
    measure = Resolve("youtube:fits0000002", lane="autoplay.tempo")
    assert similar_found(start, song_first).effects == (*asked, measure)


def test_the_look_asks_the_first_to_measure_once_ordered_by_tempo() -> None:
    deck = PlaybackState(Track("youtube:seed0000000", "Deck", 240.0, "Alpha"))
    analyzed = (
        VideoTempo("youtube:seed0000000", Tempo(100.0, 100.0)),
        VideoTempo("youtube:near0000001", Tempo(101.0, 101.0)),
    )
    start = State().put(deck).put(AutoplayState(analyzed=analyzed, settled=True))
    names = (("alfa", "Alpha"), ("beta", "Beta"), ("near", "Alpha"))
    hits = (Hit(f"youtube:{n}0000001", n, 200.0, c, None) for n, c in names)
    tracks = tuple(Similar(hit, "song") for hit in hits)
    done = similar_found(start, SimilarFound(ASKED, tracks))
    order = [each.title for each in done.state[QueueState].items]
    asked = (Resolve("youtube:alfa0000001", lane="autoplay.tempo"),)
    assert (order, done.effects) == (["beta", "near", "alfa"], asked)


def test_the_entries_of_an_older_list_go_first_in_the_new_one_in_its_order() -> None:
    names = [f"{name:0<11}" for name in ("aa", "cc", "bb", "xx")]
    older = tuple(map(similar, names, ("song", "video", "video", "song")))
    album = AlbumTrack("youtube:album000000c", "cc", None, None, 200.0)
    looked_up = (VideoAlbumTrack(older[1].hit.ref, album),)
    swapped = replace(entry("q2", names[1]), ref=album.ref)
    mine = Entry("q0", "youtube:mine0000000", "Mine")
    items = (mine, entry("q1", names[2], "video"), swapped, entry("q3", names[0]))
    start = State().put(QueueState(items, next_qid=4))
    start = start.put(AutoplayState(found=older, looked_up=looked_up))
    answer = SimilarFound(ASKED, (older[0], similar("n1000000000")))
    after = similar_found(start, answer).state
    assert after[AutoplayState].found == (*older[:3], answer.tracks[1])


def test_with_no_tempo_a_new_radio_keeps_the_five_similar_entries_queued() -> None:
    names = [f"{name:0<11}" for name in "aa bb cc dd ee n0 n1 n2 n3".split()]
    items = tuple(entry(f"q{n}", name) for n, name in enumerate(names[:5]))
    start = State().put(QueueState(items, next_qid=5))
    start = start.put(AutoplayState(found=tuple(map(similar, names[:5]))))
    radio = tuple(map(similar, (*names[5:7], names[2], *names[7:], names[4])))
    after = similar_found(start, SimilarFound(ASKED, radio)).state
    assert [each.title for each in after[QueueState].items] == names[:5]


def test_an_answer_for_a_video_the_deck_left_for_a_chosen_one_is_dropped() -> None:
    answer = SimilarFound(ASKED, (similar("new00000000"),))
    video = State().put(PlaybackState(Track("youtube:chosen00001", "Chosen")))
    assert similar_found(video, answer).state[QueueState].items == ()


def test_an_answer_after_the_deck_end_tells_the_queue() -> None:
    found = SimilarFound(ASKED, (similar("fits0000001"),))
    deck = PlaybackState(Track("youtube:seed0000000", "Seed"), "ended")
    queue = QueueState(items=(entry("q0", "fits0000001"),), next_qid=1)
    after = State().put(AutoplayState(found=found.tracks)).put(queue).put(deck)
    told = (NextChanged(), SimilarOrderedAfterEnd())
    assert similar_found(State().put(deck), found) == Outcome(after, events=told)
