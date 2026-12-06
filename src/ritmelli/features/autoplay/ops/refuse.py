from dataclasses import replace

from ritmelli.features.autoplay.ops.songs import leave_out_songs
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.queue.state import Entry
from ritmelli.kernel import State


def refuse(state: State, entries: tuple[Entry, ...], /) -> State:
    autoplay = state[AutoplayState]
    similar = [entry for entry in entries if entry.similar]
    refused = tuple(dict.fromkeys((*autoplay.refused, *(each.ref for each in similar))))
    return leave_out_songs(state.put(replace(autoplay, refused=refused)), similar)
