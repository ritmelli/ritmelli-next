from ritmelli.features.library.state import LibraryState, Record
from ritmelli.kernel import State


def played(state: State, ref: str | None, /) -> Record | None:
    shelf = state[LibraryState].shelf
    return next(
        (
            each
            for each in shelf
            if ref in (f"shelf:{each.id}", f"youtube:{each.youtube_id}")
        ),
        None,
    )
