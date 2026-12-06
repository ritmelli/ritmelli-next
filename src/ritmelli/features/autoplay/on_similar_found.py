from dataclasses import replace

from ritmelli.features.autoplay.ops.ask_similar import ask_similar
from ritmelli.features.autoplay.ops.look_again import look_again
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
    held = {place.get(each.ref) for each in state[QueueState].items if each.similar}
    kept = [each for at, each in enumerate(autoplay.found) if at in held]
    refs = {each.hit.ref for each in kept}
    new = (each for each in event.tracks if each.hit.ref not in refs)
    ordered = order_by_tempo(state.put(replace(autoplay, found=(*kept, *new))))
    looked: Outcome[Result] = (
        Outcome(ordered.state) if ordered.effects else look_again(ordered.state)
    )
    effects = (*ordered.effects, *looked.effects)
    return replace(ordered, state=looked.state, effects=effects)
