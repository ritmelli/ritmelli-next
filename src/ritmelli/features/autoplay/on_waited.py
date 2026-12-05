from dataclasses import replace

from ritmelli.features.autoplay.ops.ask_tempo import ask_tempo
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.autoplay.tuning import MEASURE_AFTER
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.clock.effects import Wait, Waited
from ritmelli.sources.effects import FindAlbumTrack


@on(Waited)
def waited(state: State, event: Waited, /) -> Outcome[Result]:
    if event.of.lane == "autoplay.failed":
        return _failed_waited(state)
    if state[PlaybackState].status != "playing":
        return Outcome(state)
    return ask_tempo(state)


def _failed_waited(state: State, /) -> Outcome[Result]:
    autoplay = state[AutoplayState]
    kept = tuple(each for each in autoplay.analyzed if each.tempo is not None)
    freed = state.put(replace(autoplay, analyzed=kept, failed_lookups=()))
    queued = {each.ref for each in state[QueueState].items}
    lookups = tuple(
        FindAlbumTrack(each.hit, each.kind)
        for each in autoplay.failed_lookups
        if each.hit.ref in queued
    )
    would_ask = autoplay.analyzing is None and ask_tempo(freed).effects
    wait = (Wait(MEASURE_AFTER, lane="autoplay.tempo"),) if would_ask else ()
    return Outcome(freed, effects=(*lookups, *wait))
