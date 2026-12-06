from dataclasses import replace

from ritmelli.features.autoplay.ops.ask_similar import deck_video
from ritmelli.features.autoplay.ops.look_again import look_again
from ritmelli.features.autoplay.ops.next_hour import left_to_add
from ritmelli.features.autoplay.ops.order_by_tempo import order_with_next_hour
from ritmelli.features.autoplay.ops.unanswered import unanswered
from ritmelli.features.autoplay.ops.unmeasured import unmeasured
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.sources.effects import SimilarFound


@on(SimilarFound)
def similar_found(state: State, event: SimilarFound, /) -> Outcome[Result]:
    autoplay = state[AutoplayState]
    moved_on = deck_video(state) not in {None, event.of.ref}
    if not autoplay.on or (moved_on and not autoplay.found):
        return Outcome(state)
    found = autoplay.found if left_to_add(state) else event.tracks
    ordered = order_with_next_hour(state.put(replace(autoplay, found=found)))
    first = next(iter(unmeasured(ordered.state)), None)
    waits = first in unanswered(ordered.state)
    looked: Outcome[Result] = (
        Outcome(ordered.state) if waits else look_again(ordered.state)
    )
    effects = (*ordered.effects, *looked.effects)
    return replace(ordered, state=looked.state, effects=effects)
