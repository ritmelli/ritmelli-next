from dataclasses import replace

from ritmelli.features.autoplay.ops.left_out import left_out
from ritmelli.features.autoplay.ops.refuse import refuse
from ritmelli.features.queue.state import QueueState
from ritmelli.features.transition.state import NextChanged
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.sources.effects import AlbumTrackFound


@on(AlbumTrackFound)
def swap_for_album_track(state: State, event: AlbumTrackFound, /) -> Outcome[Result]:
    queue, track, video = state[QueueState], event.track, event.of.hit.ref
    entry = next(
        (each for each in queue.items if each.similar and each.ref == video), None
    )
    if track is None or entry is None or track.ref in left_out(state):
        return Outcome(state)
    swapped = replace(
        entry,
        ref=track.ref,
        title=track.title,
        duration=track.duration,
        channel=track.artist,
        thumb=track.cover or entry.thumb,
    )
    items = tuple(swapped if each is entry else each for each in queue.items)
    again = (NextChanged(swapped=True),) if entry is queue.items[0] else ()
    after = refuse(state.put(replace(queue, items=items)), (entry,))
    return Outcome(after, events=again)
