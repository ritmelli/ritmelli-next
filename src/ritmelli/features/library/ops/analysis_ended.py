from dataclasses import replace

from ritmelli.features.library.ops.analysis_if_due import analysis_if_due
from ritmelli.features.library.ops.in_use import in_use
from ritmelli.features.library.ops.listened import listened
from ritmelli.features.library.ops.played import played
from ritmelli.features.library.state import LibraryState
from ritmelli.kernel import Outcome, Result, State
from ritmelli.storage.effects import DeleteAudio


def analysis_ended(state: State, record: str, /) -> Outcome[Result]:
    library = state[LibraryState]
    analyzed = (*library.analyzed, record)
    ended = state.put(replace(library, analyzed=analyzed, analyzing=None))
    ref = f"shelf:{record}"
    kept = played(ended, ref) is not None
    gone = () if kept else (DeleteAudio(record, in_use(ended, ref)),)
    on_deck = listened(ended)
    if on_deck is None:
        return Outcome(ended, effects=gone)
    return analysis_if_due(ended, on_deck, gone)
