from dataclasses import replace

from ritmelli.features.autoplay.ops.look_again import look_again
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.autoplay.tuning import FAILED_AGAIN_AFTER
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import AlbumTrackFailed, Similar


@on(AlbumTrackFailed)
def album_lookup_failed(state: State, event: AlbumTrackFailed, /) -> Outcome[Result]:
    autoplay, asked = state[AutoplayState], event.of
    if any(each.hit.ref == asked.hit.ref for each in autoplay.failed_lookups):
        return Outcome(state)
    failed = (*autoplay.failed_lookups, Similar(asked.hit, asked.kind))
    looked = look_again(state.put(replace(autoplay, failed_lookups=failed)))
    return Outcome(looked.state, effects=(Wait(FAILED_AGAIN_AFTER), *looked.effects))
