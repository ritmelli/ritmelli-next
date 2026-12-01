from ritmelli.features.request.on_songs_failed import searched
from ritmelli.features.request.on_tracks_found import Requested, answered
from ritmelli.kernel import Outcome, State, on
from ritmelli.sources.effects import SongsFound


@on(SongsFound)
def songs_found(state: State, event: SongsFound, /) -> Outcome[Requested]:
    if event.hits:
        return answered(state, event)
    return searched(state, event.of)
