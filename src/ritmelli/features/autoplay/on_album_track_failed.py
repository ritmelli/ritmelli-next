from dataclasses import replace

from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.autoplay.tuning import FAILED_AGAIN_AFTER
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import AlbumTrackFailed, Similar


@on(AlbumTrackFailed)
def keep_failed_lookup(state: State, event: AlbumTrackFailed, /) -> Outcome[Result]:
    autoplay = state[AutoplayState]
    failed = (*autoplay.failed_lookups, Similar(event.of.hit, event.of.kind))
    again = Wait(FAILED_AGAIN_AFTER, lane="autoplay.failed")
    kept = state.put(replace(autoplay, failed_lookups=failed))
    return Outcome(kept, effects=(again,))
