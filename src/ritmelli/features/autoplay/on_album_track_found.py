from dataclasses import replace

from ritmelli.features.autoplay.ops.swap import swap
from ritmelli.features.autoplay.state import AutoplayState, VideoAlbumTrack
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.sources.effects import AlbumTrackFound
from ritmelli.storage.effects import SaveAlbumTracks


@on(AlbumTrackFound)
def swap_for_album_track(state: State, event: AlbumTrackFound, /) -> Outcome[Result]:
    autoplay, video = state[AutoplayState], event.of.hit.ref
    looked_up = (*autoplay.looked_up, VideoAlbumTrack(video, event.track))
    kept = state.put(replace(autoplay, looked_up=looked_up))
    saved = SaveAlbumTracks(looked_up)
    return Outcome(swap(kept, video, event.track), effects=(saved,))
