import pytest

from ritmelli.audio.effects import DropTransition
from ritmelli.features.autoplay.state import AlbumTracksAsked, AutoplayState, VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.features.playback.state import Anchor, PlaybackState
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.transition.on_deck_changed import deck_changed
from ritmelli.features.transition.on_deck_changed_test import (
    ARMED,
    EMPTY_QUEUE,
    MOVED,
    ONE,
)
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import FindAlbumTrack, Hit, Similar

LOADING = PlaybackState(ONE, "loading", anchor=Anchor(0, 0.0), starting=True)


@pytest.mark.parametrize("deck", [PlaybackState(), LOADING])
def test_a_stop_or_a_load_with_the_transition_armed_leaves_nothing_armed(
    deck: PlaybackState,
) -> None:
    state = EMPTY_QUEUE.put(deck).put(ARMED)
    assert deck_changed(state, MOVED) == Outcome(
        state.put(TransitionState()), effects=(DropTransition(),)
    )


def test_a_seek_frees_the_first_entry_held_and_orders_the_similar_entries() -> None:
    held = Entry("q1", "youtube:held0000001", "Held", 200.0, similar=True)
    near = Entry("q2", "youtube:near0000001", "Near", 200.0, similar=True)
    tempos = (
        VideoTempo(ONE.ref, Tempo(118.0, 120.0)),
        VideoTempo(near.ref, Tempo(121.0, 121.0)),
    )
    queue = QueueState(items=(held, near))
    state = State().put(PlaybackState(ONE, "playing")).put(queue)
    state = state.put(AutoplayState(analyzed=tempos))
    state = state.put(TransitionState(stage="finding", qid="q1"))
    left = deck_changed(state, MOVED).state[QueueState].items
    assert [each.qid for each in left] == ["q2", "q1"]


@pytest.mark.parametrize("deck", [PlaybackState(), PlaybackState(ONE, "playing")])
def test_a_stop_or_a_seek_asks_the_album_of_a_listed_clip(deck: PlaybackState) -> None:
    clip = Similar(Hit("youtube:clip0000001", "Clip", 200.0, None, None), "video")
    state = EMPTY_QUEUE.put(deck).put(ARMED).put(AutoplayState(found=(clip,)))
    asked = AlbumTracksAsked((FindAlbumTrack(clip.hit, "video"),))
    assert deck_changed(state, MOVED).events == (asked,)
