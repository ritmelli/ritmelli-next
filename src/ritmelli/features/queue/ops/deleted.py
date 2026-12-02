from ritmelli.features.library.state import LibraryState
from ritmelli.kernel import State


def deleted(state: State, ref: str, /) -> bool:
    shelf = state[LibraryState].shelf
    return ref.startswith("shelf:") and all(f"shelf:{each.id}" != ref for each in shelf)
