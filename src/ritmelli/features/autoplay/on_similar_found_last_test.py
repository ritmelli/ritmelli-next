from ritmelli.features.autoplay.on_similar_found import similar_found
from ritmelli.features.autoplay.on_similar_found_base_test import (
    BASE,
    LAST,
    answer,
    radios,
)
from ritmelli.features.autoplay.ops.ask_similar import ask_similar
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import State
from ritmelli.sources.effects import Hit, Similar

NEWER = "youtube:similar0002"
USED = Similar(Hit("youtube:played00001", "Played", 200.0, "Played", None), "song")
DECK = PlaybackState(Track(NEWER, "Newer"), "playing")


def _asking(last: str, /) -> State:
    used = AutoplayState(
        found=(USED,), found_of=BASE, last_similar=last, asking_similar=True
    )
    return State().put(DECK).put(QueueState(played=(USED.hit.ref,))).put(used)


def test_the_radio_of_the_last_similar_track_is_the_list_after_a_newer_one() -> None:
    done = similar_found(_asking(NEWER), answer(LAST, 2))
    autoplay, queued = done.state[AutoplayState], done.state[QueueState].items
    assert (autoplay.found_of, len(queued), radios(done)) == (LAST, 2, [NEWER])


def test_an_empty_radio_of_the_last_similar_track_keeps_the_used_list() -> None:
    done = similar_found(_asking(LAST), answer(LAST, 0))
    assert (radios(done), ask_similar(done.state).effects) == ([], ())
