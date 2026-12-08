from dataclasses import replace

from ritmelli.features.autoplay.ops.ask_album_tracks import next_album_lookups
from ritmelli.features.autoplay.state import AlbumTracksAsked, AutoplayState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.sources.effects import FindAlbumTrack


@on(AlbumTracksAsked)
def album_tracks_asked(state: State, event: AlbumTracksAsked, /) -> Outcome[Result]:
    autoplay = state[AutoplayState]
    asked = {each.hit.ref for each in event.lookups if isinstance(each, FindAlbumTrack)}
    looking = tuple(each for each in autoplay.looking_up if each not in asked)
    return next_album_lookups(state.put(replace(autoplay, looking_up=looking)))
