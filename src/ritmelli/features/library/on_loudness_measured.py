from dataclasses import replace

from ritmelli.audio.effects import LoudnessMeasured
from ritmelli.features.library.ops.loaded import loaded
from ritmelli.features.library.state import LibraryState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.storage.effects import SaveShelf


@on(LoudnessMeasured)
def loudness_measured(state: State, event: LoudnessMeasured, /) -> Outcome[Result]:
    record, library = loaded(state), state[LibraryState]
    if record is None:
        return Outcome(state)
    shelf = tuple(
        replace(each, lufs=event.lufs) if each is record else each
        for each in library.shelf
    )
    kept = state.put(replace(library, shelf=shelf))
    return Outcome(kept, effects=(SaveShelf(shelf),))
