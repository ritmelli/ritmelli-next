from dataclasses import replace

from ritmelli.features.library.state import LibraryState
from ritmelli.kernel import State


def heard_as(state: State, before: str, after: str, /) -> State:
    library = state[LibraryState]
    if library.listen_ref != before:
        return state
    return state.put(replace(library, listen_ref=after))
