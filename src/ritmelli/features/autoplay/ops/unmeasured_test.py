from dataclasses import replace

import pytest

from ritmelli.features.autoplay.ops.unmeasured import unmeasured
from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import LibraryState, Record, Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State
from ritmelli.sources.effects import Hit, Similar

RECORD = Record("r1", "One", 200.0, "onshelf0001", None, None, "2026-01-01")


def similar(qid: str, ref: str, duration: float | None = 200.0, /) -> Entry:
    return Entry(qid, ref, qid, duration, similar=True)


def test_the_deck_then_the_last_chosen_entry_then_the_similar_ones() -> None:
    deck = PlaybackState(Track("youtube:deck0000001", "Deck", 240.0), "playing")
    items = (
        Entry("q1", "youtube:chosen00001", "One", 150.0),
        Entry("q2", "youtube:chosen00002", "Two", 160.0),
        similar("q3", "youtube:similar0001", 170.0),
        similar("q4", "youtube:similar0002", 180.0),
    )
    state = State().put(deck).put(QueueState(items=items))
    assert list(unmeasured(state).items()) == [
        ("youtube:deck0000001", 240.0),
        ("youtube:chosen00002", 160.0),
        ("youtube:similar0001", 170.0),
        ("youtube:similar0002", 180.0),
    ]


def test_no_measured_video_or_record_and_no_link_but_an_unknown_length() -> None:
    shelf = (
        replace(RECORD, tempo=Tempo(120.0, 120.0)),
        replace(RECORD, id="r2", youtube_id="onshelf0002"),
    )
    items = (
        similar("q1", "youtube:nolength001", None),
        similar("q2", "youtube:https://a.example/b"),
        similar("q3", "youtube:measured001"),
        similar("q4", "youtube:onshelf0001"),
        similar("q5", "youtube:onshelf0002"),
        similar("q6", "youtube:similar0001"),
    )
    measured = AutoplayState(analyzed=(VideoTempo("youtube:measured001", None),))
    library = LibraryState(shelf=shelf, analyzed=("r2",))
    state = State().put(library).put(measured).put(QueueState(items=items))
    assert unmeasured(state) == {
        "youtube:nolength001": None,
        "youtube:similar0001": 200.0,
    }


def test_the_deck_record_then_the_last_chosen_record_then_a_similar_one() -> None:
    two = replace(RECORD, id="r2", youtube_id=None)
    three = replace(RECORD, id="r3", youtube_id="onshelf0003")
    deck = PlaybackState(Track("shelf:r1", "One", 200.0), "playing")
    items = (
        Entry("q1", "shelf:r2", "Two", 200.0),
        similar("q3", "youtube:onshelf0003"),
    )
    queue = QueueState(items=items)
    library = LibraryState(shelf=(RECORD, two, three))
    state = State().put(library).put(deck).put(queue)
    found = ["shelf:r1", "shelf:r2", "youtube:onshelf0003"]
    assert list(unmeasured(state)) == found


@pytest.mark.parametrize(
    ("ref", "found"),
    [
        ("youtube:https://a.example/deck", ["youtube:https://a.example/deck"]),
        ("shelf:gone", []),
    ],
)
def test_a_link_on_the_deck_is_measured_and_one_in_the_queue_is_not(
    ref: str, found: list[str]
) -> None:
    deck = PlaybackState(Track(ref, "Deck", 240.0), "playing")
    queue = QueueState(
        items=(Entry("q1", "youtube:https://a.example/b", "One", 150.0),)
    )
    assert list(unmeasured(State().put(deck).put(queue))) == found


def test_the_next_hour_of_the_list_and_at_least_five_none_past_them() -> None:
    found = tuple(
        Similar(Hit(f"youtube:{n:0>11}", str(n), 1200.0, None, None), "song")
        for n in range(8)
    )
    items = (similar("q0", found[0].hit.ref, 1200.0),)
    state = State().put(QueueState(items=items)).put(AutoplayState(found=found))
    assert list(unmeasured(state)) == [each.hit.ref for each in found[:5]]
