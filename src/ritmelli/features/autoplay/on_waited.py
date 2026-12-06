from dataclasses import replace

from ritmelli.features.autoplay.ops.ask_tempo import ask_tempo
from ritmelli.features.autoplay.ops.look_again import look_again
from ritmelli.features.autoplay.ops.measure_after_planning import measure_after_planning
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.autoplay.tuning import MEASURE_AFTER
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.clock.effects import Wait, Waited
from ritmelli.sources.effects import FindAlbumTrack


@on(Waited)
def waited(state: State, event: Waited, /) -> Outcome[Result]:
    if event.of.lane is None:
        return _failed_lookup_waited(state)
    if event.of.lane == "autoplay.failed":
        return _failed_waited(state)
    if event.of.lane == "autoplay.settle":
        return look_again(state.put(replace(state[AutoplayState], settled=True)))
    measuring = state[AutoplayState].analyzing
    if measuring is not None:
        return measure_after_planning(state, measuring)
    return ask_tempo(state)


def _failed_waited(state: State, /) -> Outcome[Result]:
    autoplay = state[AutoplayState]
    kept = tuple(each for each in autoplay.analyzed if each.tempo is not None)
    freed = state.put(replace(autoplay, analyzed=kept))
    would_ask = autoplay.analyzing is None and ask_tempo(freed).effects
    wait = (Wait(MEASURE_AFTER, lane="autoplay.tempo"),) if would_ask else ()
    return Outcome(freed, effects=wait)


def _failed_lookup_waited(state: State, /) -> Outcome[Result]:
    autoplay = state[AutoplayState]
    oldest, later = autoplay.failed_lookups[0], autoplay.failed_lookups[1:]
    left = state.put(replace(autoplay, failed_lookups=later))
    items = state[QueueState].items
    known = any(each.ref == oldest.hit.ref for each in autoplay.looked_up)
    queued = any(each.similar and each.ref == oldest.hit.ref for each in items)
    again = (FindAlbumTrack(oldest.hit, oldest.kind),) if queued and not known else ()
    return Outcome(left, effects=again)
