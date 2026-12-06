from ritmelli.features.library.state import LibraryState, Record
from ritmelli.kernel import State


def analysis_due(state: State, record: Record, /) -> bool:
    return record.tempo is None and record.id not in state[LibraryState].analyzed
