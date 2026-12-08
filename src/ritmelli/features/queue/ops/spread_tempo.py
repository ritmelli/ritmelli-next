from dataclasses import replace

from ritmelli.features.autoplay.ops.tempo_of import tempo_of
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import State


def spread_tempo(state: State, /) -> State:
    def with_tempo[T: (Entry, Track)](each: T) -> T:
        return replace(each, tempo=tempo_of(state, each.ref, each.video) or each.tempo)

    queue, deck = state[QueueState], state[PlaybackState]
    transition = state[TransitionState]
    items = tuple(map(with_tempo, queue.items))
    history = tuple(map(with_tempo, queue.history))
    track = None if deck.track is None else with_tempo(deck.track)
    on_arm = transition.armed
    armed = None if on_arm is None else replace(on_arm, entry=with_tempo(on_arm.entry))
    return (
        state.put(replace(queue, items=items, history=history))
        .put(replace(deck, track=track))
        .put(replace(transition, armed=armed))
    )
