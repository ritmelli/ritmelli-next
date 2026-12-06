from ritmelli.features.autoplay.state import AlbumTracksAsked
from ritmelli.kernel import Outcome, Result, State, on


@on(AlbumTracksAsked)
def album_tracks_asked(state: State, event: AlbumTracksAsked, /) -> Outcome[Result]:
    return Outcome(state, effects=event.lookups)
