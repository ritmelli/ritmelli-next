from ritmelli.features.library.state import LibraryState, Record
from ritmelli.kernel import State


def shelved(state: State, youtube_id: str, /) -> Record | None:
    shelf = state[LibraryState].shelf
    return next((each for each in shelf if each.youtube_id == youtube_id), None)
