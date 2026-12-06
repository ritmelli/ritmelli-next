from dataclasses import replace

from ritmelli.features.autoplay.ops.left_out import left_out
from ritmelli.features.autoplay.ops.refuse import refuse
from ritmelli.features.autoplay.ops.tempo_of import tempo_of
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State
from ritmelli.sources.effects import AlbumTrack


def swap(state: State, video: str, track: AlbumTrack | None, /) -> State:
    queue = state[QueueState]
    entry = next(
        (each for each in queue.items if each.similar and each.ref == video), None
    )
    if track is None or entry is None or track.ref in left_out(state):
        return state
    items = tuple(
        swapped(state, each, track) if each is entry else each for each in queue.items
    )
    return refuse(state.put(replace(queue, items=items)), (entry,))


def swapped(state: State, entry: Entry, track: AlbumTrack | None, /) -> Entry:
    if track is None:
        return entry
    return replace(
        entry,
        ref=track.ref,
        title=track.title,
        duration=track.duration,
        channel=track.artist,
        thumb=track.cover or entry.thumb,
        kind="song",
        tempo=tempo_of(state, track.ref),
    )
