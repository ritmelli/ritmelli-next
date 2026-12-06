from dataclasses import replace

from ritmelli.features.autoplay.ops.ask_similar import ask_similar
from ritmelli.features.autoplay.ops.order_by_tempo import order_by_tempo
from ritmelli.features.autoplay.state import AutoplayState, SimilarAsked
from ritmelli.features.autoplay.tuning import MEASURE_AFTER
from ritmelli.features.queue.ops.next_changed import next_changed
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.analysis.effects import StopAnalysis
from ritmelli.ports.clock.effects import Wait


@on(SimilarAsked)
def similar_asked(state: State, _event: SimilarAsked, /) -> Outcome[Result]:
    autoplay = state[AutoplayState]
    measuring = autoplay.analyzing is not None
    stop = (StopAnalysis(lane="autoplay.tempo"),) if measuring else ()
    wait = (Wait(MEASURE_AFTER, lane="autoplay.tempo"),) if autoplay.on else ()
    left = order_by_tempo(state.put(replace(autoplay, analyzing=None)))
    effects = (*ask_similar(state), *stop, *wait, *left.effects)
    return replace(left, effects=effects, events=next_changed(state, left.state))
