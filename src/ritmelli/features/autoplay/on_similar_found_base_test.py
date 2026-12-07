import pytest

from ritmelli.features.autoplay.on_similar_found import similar_found
from ritmelli.features.autoplay.on_waited import waited
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import Outcome, Result, State
from ritmelli.ports.clock.effects import Wait, Waited
from ritmelli.sources.effects import FindSimilar, Hit, Similar, SimilarFound

BASE = "youtube:chosen00001"
LAST = "youtube:similar0001"
LANE = "autoplay.similar"


def radio(video: str, /) -> FindSimilar:
    return FindSimilar(video, 50, 60.0, 600.0, lane=LANE)


def answer(video: str, count: int, /) -> SimilarFound:
    hits = (
        Hit(f"youtube:track{n:06d}", f"T{n}", 200.0, f"A{n}", None)
        for n in range(count)
    )
    return SimilarFound(radio(video), tuple(Similar(hit, "song") for hit in hits))


def radios(done: Outcome[Result], /) -> list[str]:
    return [each.ref for each in done.effects if isinstance(each, FindSimilar)]


def test_the_retry_with_no_video_on_the_deck_asks_the_base_and_fills_the_room() -> None:
    deck = PlaybackState(Track("shelf:r1", "No video"), "playing")
    start = State().put(deck).put(AutoplayState(found_of=BASE))
    retried = waited(start, Waited(Wait(60.0, lane=LANE), "2026-01-01T00:01:00+00:00"))
    done = similar_found(retried.state, answer(BASE, 6))
    similar = [each.similar for each in done.state[QueueState].items]
    assert (retried.effects, similar) == ((radio(BASE),), [True] * 5)


@pytest.mark.parametrize(
    ("count", "last", "asked", "base"),
    [(2, LAST, [LAST], BASE), (0, LAST, [LAST], LAST), (0, None, [], BASE)],
)
def test_a_short_radio_of_the_chosen_track_goes_on_to_the_last_similar_track(
    count: int, last: str | None, asked: list[str], base: str
) -> None:
    deck = PlaybackState(Track(BASE, "Chosen"), "playing")
    asking = AutoplayState(found_of=BASE, last_similar=last, asking_similar=True)
    done = similar_found(State().put(deck).put(asking), answer(BASE, count))
    assert (radios(done), done.state[AutoplayState].found_of) == (asked, base)


def test_an_answer_for_a_base_a_chosen_track_replaced_asks_for_that_track() -> None:
    chosen = "youtube:chosen00002"
    deck = PlaybackState(Track(chosen, "Chosen"), "playing")
    asking = AutoplayState(found_of=chosen, last_similar=LAST, asking_similar=True)
    done = similar_found(State().put(deck).put(asking), answer(BASE, 6))
    assert (done.state[QueueState].items, radios(done)) == ((), [chosen])


def test_an_answer_with_autoplay_off_ends_the_radio_in_flight() -> None:
    off = AutoplayState(on=False, found_of=BASE, asking_similar=True)
    done = similar_found(State().put(off), answer(BASE, 6))
    assert done == Outcome(State().put(AutoplayState(on=False, found_of=BASE)))
