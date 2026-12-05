from ritmelli.features.autoplay.ops.look_again import look_again
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.sources.effects import AlbumTrackFailed


@on(AlbumTrackFailed)
def album_search_failed(state: State, _event: AlbumTrackFailed, /) -> Outcome[Result]:
    return look_again(state)
