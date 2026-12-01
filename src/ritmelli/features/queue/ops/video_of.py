from ritmelli.features.library.state import LibraryState
from ritmelli.kernel import State


def video_of(state: State, ref: str, /) -> str:
    shelf = state[LibraryState].shelf
    found = next((each.youtube_id for each in shelf if f"shelf:{each.id}" == ref), None)
    return f"youtube:{found}" if found else ref
