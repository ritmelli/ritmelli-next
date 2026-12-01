from ritmelli.features.request.on_tracks_found import Requested
from ritmelli.kernel import Outcome, State, on
from ritmelli.sources.effects import FindSongs, SearchTracks, SongsFailed


def searched(state: State, songs: FindSongs, /) -> Outcome[Requested]:
    search = SearchTracks(songs.text, songs.count, 0, tag=songs.tag)
    return Outcome(state, reply_on=search)


@on(SongsFailed)
def songs_failed(state: State, event: SongsFailed, /) -> Outcome[Requested]:
    return searched(state, event.of)
