from dataclasses import replace

from ritmelli.features.library.state import LibraryState
from ritmelli.kernel import State


def analysis_ended(state: State, /, *analyzed: str) -> State:
    library = state[LibraryState]
    done = (*library.analyzed, *analyzed)
    return state.put(replace(library, analyzed=done, analyzing=None))
