from dataclasses import replace

from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.queue.state import Entry
from ritmelli.kernel import State


def refuse(state: State, entries: tuple[Entry, ...], /) -> State:
    autoplay = state[AutoplayState]
    similar = [entry.ref for entry in entries if entry.similar]
    refused = tuple(dict.fromkeys((*autoplay.refused, *similar)))
    return state.put(replace(autoplay, refused=refused))
