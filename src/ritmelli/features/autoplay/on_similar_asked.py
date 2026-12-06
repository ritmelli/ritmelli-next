from dataclasses import replace

from ritmelli.features.autoplay.ops.ask_similar import ask_similar
from ritmelli.features.autoplay.ops.order_by_tempo import order_by_tempo
from ritmelli.features.autoplay.state import AutoplayState, SimilarAsked
from ritmelli.features.autoplay.tuning import MEASURE_AFTER
from ritmelli.features.queue.ops.next_changed import next_changed
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.clock.effects import Wait


@on(SimilarAsked)
def similar_asked(state: State, event: SimilarAsked, /) -> Outcome[Result]:
    autoplay, new = state[AutoplayState], event.new_track
    settled = autoplay.settled and not new
    wait = (Wait(MEASURE_AFTER, lane="autoplay.settle"),) if new else ()
    left = order_by_tempo(state.put(replace(autoplay, settled=settled)))
    effects = (*ask_similar(state), *wait)
    return Outcome(left, effects=effects, events=next_changed(state, left))
