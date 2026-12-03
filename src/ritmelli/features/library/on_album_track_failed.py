from ritmelli.features.library.tuning import COVER_RETRY
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import AlbumTrackFailed


@on(AlbumTrackFailed)
def album_track_failed(state: State, _event: AlbumTrackFailed, /) -> Outcome[Result]:
    return Outcome(state, effects=(Wait(COVER_RETRY, lane="library.covers"),))
