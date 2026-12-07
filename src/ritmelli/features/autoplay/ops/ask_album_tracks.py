from ritmelli.features.autoplay.state import AlbumTracksAsked
from ritmelli.kernel import Outcome, Result


def ask_album_tracks(ordered: Outcome[Result], /) -> tuple[AlbumTracksAsked, ...]:
    return (AlbumTracksAsked(ordered.effects),) if ordered.effects else ()
