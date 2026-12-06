from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.ops.wants_channel import wants_channel
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.clock.effects import Waited
from ritmelli.sources.effects import FindChannel


@on(Waited)
def waited(state: State, _event: Waited, /) -> Outcome[Result]:
    deck_and_next = (state[PlaybackState].track, *state[QueueState].items[:1])
    refs = [ref for t in deck_and_next if t is not None and (ref := wants_channel(t))]
    return Outcome(state, effects=tuple(map(FindChannel, dict.fromkeys(refs))))
