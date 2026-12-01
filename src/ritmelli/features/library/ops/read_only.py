from ritmelli.features.library.state import LibraryState
from ritmelli.kernel import State


def read_only(state: State, /) -> bool:
    return "library/shelf.json" in state[LibraryState].unread
