from dataclasses import replace

from ritmelli.features.autoplay.ops.ask_album_tracks import next_album_lookups
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.sources.effects import AlbumTrackSkipped


@on(AlbumTrackSkipped)
def album_lookup_skipped(state: State, event: AlbumTrackSkipped, /) -> Outcome[Result]:
    autoplay = state[AutoplayState]
    looking = tuple(each for each in autoplay.looking_up if each != event.of.hit.ref)
    return next_album_lookups(state.put(replace(autoplay, looking_up=looking)))
