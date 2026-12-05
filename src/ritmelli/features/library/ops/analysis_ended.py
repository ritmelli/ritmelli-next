from dataclasses import replace

from ritmelli.features.library.ops.in_use import in_use
from ritmelli.features.library.ops.played import played
from ritmelli.features.library.state import LibraryState
from ritmelli.kernel import Outcome, Result, State
from ritmelli.storage.effects import AudioReleased


def analysis_ended(
    state: State, record: str, stream: str | None, /, *, next_listen: bool
) -> Outcome[Result]:
    library = state[LibraryState]
    analyzed = library.analyzed if next_listen else (*library.analyzed, record)
    ended = state.put(replace(library, analyzed=analyzed, analyzing=None))
    ref = f"shelf:{record}"
    if stream is None or played(ended, ref) is not None or in_use(ended, ref):
        return Outcome(ended)
    return Outcome(ended, effects=(AudioReleased(stream),))
