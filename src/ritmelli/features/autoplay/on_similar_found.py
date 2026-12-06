from dataclasses import replace

from ritmelli.features.autoplay.ops.ask_similar import ask_similar
from ritmelli.features.autoplay.ops.order_by_tempo import order_with_next_hour
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.sources.effects import SimilarFound


@on(SimilarFound)
def similar_found(state: State, event: SimilarFound, /) -> Outcome[Result]:
    autoplay = state[AutoplayState]
    moved_on = any(each.ref != event.of.ref for each in ask_similar(state))
    if not autoplay.on or (moved_on and not autoplay.found):
        return Outcome(state)
    return order_with_next_hour(state.put(replace(autoplay, found=event.tracks)))
