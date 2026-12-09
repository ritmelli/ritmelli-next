from dataclasses import replace

import pytest

from ritmelli.features.autoplay.on_similar_found import similar_found
from ritmelli.features.autoplay.on_similar_found_test import ASKED, MINE, entry, similar
from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import QueueState, SimilarOrderedAfterEnd
from ritmelli.features.transition.state import NextChanged
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import (
    FindAlbumTrack,
    FindSimilar,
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
        found=found.tracks,
        found_of=ASKED.ref,
        analyzing=added.ref,
        analyzing_duration=200.0,
        settled=True,
    )
    after = filled.put(measuring)
    resolve = Resolve(added.ref, lane="autoplay.tempo")
    assert similar_found(start, found) == Outcome(after, effects=(resolve,))
    clip = similar("fits0000001", "video")
    asked = (FindAlbumTrack(clip.hit, "video"),)
    clips = SimilarFound(ASKED, (clip,))
    video = entry("q5", "fits0000001", "video")
    listed = start.put(
        AutoplayState(found=clips.tracks, found_of=ASKED.ref, settled=True)
    )
    listed = listed.put(replace(listed[AutoplayState], looking_up=(clip.hit.ref,)))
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


def test_an_answer_for_a_video_the_deck_left_for_a_chosen_one_is_dropped() -> None:
    chosen = "youtube:chosen00001"
    answer = SimilarFound(ASKED, (similar("new00000000"),))
    deck = PlaybackState(Track(chosen, "Chosen"))
    asking = AutoplayState(found_of=chosen, asking_similar=True)
    done = similar_found(State().put(deck).put(asking), answer)
    asked = [each.ref for each in done.effects if isinstance(each, FindSimilar)]
    assert (done.state[QueueState].items, asked) == ((), [chosen])


@pytest.mark.parametrize(
    ("played", "kept"),
    [((), "left0000001"), (("youtube:left0000001",), "late0000001")],
)
def test_a_late_answer_falls_while_the_list_has_a_track_left_and_fills_from_it(
    played: tuple[str, ...], kept: str
) -> None:
    deck = PlaybackState(Track("youtube:next0000001", "Next"), "loading")
    queue = QueueState(items=(MINE,), played=played, next_qid=5)
    listed = AutoplayState(found=(similar("left0000001"),))
    start = State().put(deck).put(queue).put(listed)
    done = similar_found(start, SimilarFound(ASKED, (similar("late0000001"),)))
    found = [each.hit.ref for each in done.state[AutoplayState].found]
    refs = [each.ref for each in done.state[QueueState].items]
    assert (found, refs) == ([f"youtube:{kept}"], [MINE.ref, f"youtube:{kept}"])


def test_an_answer_after_the_deck_end_tells_the_queue() -> None:
    found = SimilarFound(ASKED, (similar("fits0000001"),))
    deck = PlaybackState(Track("youtube:seed0000000", "Seed"), "ended")
    added = replace(entry("q0", "fits0000001"), seed_title="Seed")
    queue = QueueState(items=(added,), next_qid=1)
    listed = AutoplayState(found=found.tracks, found_of=ASKED.ref, seed_title="Seed")
    after = State().put(listed).put(queue).put(deck)
    told = (NextChanged(), SimilarOrderedAfterEnd())
    assert similar_found(State().put(deck), found) == Outcome(after, events=told)
    live = Track("youtube:https://a/b", "Live", video="seed0000000", similar=True)
    rolled = similar_found(
        State().put(PlaybackState(replace(live, seed_title="Seed"), "ended")), found
    )
    assert rolled.state[AutoplayState].seed_title == "Seed"
