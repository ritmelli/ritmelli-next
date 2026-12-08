from dataclasses import replace

from ritmelli.features.autoplay.ops.look_again import look_again
from ritmelli.features.autoplay.ops.order_by_tempo import order_by_tempo
from ritmelli.features.autoplay.ops.swap import swap
from ritmelli.features.autoplay.state import AutoplayState, VideoAlbumTrack
from ritmelli.features.queue.state import QueueState
from ritmelli.features.transition.state import NextChanged
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.sources.effects import AlbumTrackFound, FindAlbumTrack
from ritmelli.storage.effects import SaveAlbumTracks


@on(AlbumTrackFound)
def swap_for_album_track(state: State, event: AlbumTrackFound, /) -> Outcome[Result]:
    autoplay, video = state[AutoplayState], event.of.hit.ref
    rows = {each.ref: each for each in autoplay.looked_up}
    looked_up = tuple({**rows, video: VideoAlbumTrack(video, event.track)}.values())
    kept = state.put(replace(autoplay, looked_up=looked_up))
    ordered = order_by_tempo(swap(kept, video, event.track))
    after = ordered.state
    head = state[QueueState].items[:1]
    again = (NextChanged(swapped=True),) if after[QueueState].items[:1] != head else ()
    saved = SaveAlbumTracks(looked_up)
    looked = look_again(after)
    queued = {each.ref for each in after[QueueState].items}
    clips = [each for each in autoplay.found if each.hit.ref in queued]
    brought = {FindAlbumTrack(each.hit, each.kind) for each in clips}
    asked = [each for each in ordered.effects if each in brought]
    effects = (saved, *asked, *looked.effects)
    return Outcome(looked.state, effects=effects, events=again)
