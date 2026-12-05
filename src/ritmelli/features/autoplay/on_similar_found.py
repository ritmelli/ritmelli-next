from dataclasses import replace

from ritmelli.features.autoplay.ops.ask_similar import ask_similar
from ritmelli.features.autoplay.ops.next_hour import places
from ritmelli.features.autoplay.ops.order_by_tempo import order_by_tempo
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.sources.effects import SimilarFound


@on(SimilarFound)
def similar_found(state: State, event: SimilarFound, /) -> Outcome[Result]:
    autoplay = state[AutoplayState]
    moved_on = any(each.ref != event.of.ref for each in ask_similar(state))
    if not autoplay.on or (moved_on and not autoplay.found):
        return Outcome(state)
    place = places(state)
    held = {place.get(each.ref) for each in state[QueueState].items}
    kept = (each for at, each in enumerate(autoplay.found) if at in held)
    found = tuple(dict.fromkeys((*kept, *event.tracks)))
    return order_by_tempo(state.put(replace(autoplay, found=found)))
