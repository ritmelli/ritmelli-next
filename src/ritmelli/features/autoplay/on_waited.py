from dataclasses import replace

from ritmelli.features.autoplay.ops.ask_tempo import ask_tempo
from ritmelli.features.autoplay.ops.look_again import look_again
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.autoplay.tuning import MEASURE_AFTER
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.clock.effects import Wait, Waited


@on(Waited)
def waited(state: State, event: Waited, /) -> Outcome[Result]:
    if event.of.lane == "autoplay.failed":
        return _failed_waited(state)
    if event.of.lane == "autoplay.settle":
        return look_again(state.put(replace(state[AutoplayState], settled=True)))
    return ask_tempo(state)


def _failed_waited(state: State, /) -> Outcome[Result]:
    autoplay = state[AutoplayState]
    kept = tuple(each for each in autoplay.analyzed if each.tempo is not None)
    freed = state.put(replace(autoplay, analyzed=kept))
    would_ask = autoplay.analyzing is None and ask_tempo(freed).effects
    wait = (Wait(MEASURE_AFTER, lane="autoplay.tempo"),) if would_ask else ()
    return Outcome(freed, effects=wait)
