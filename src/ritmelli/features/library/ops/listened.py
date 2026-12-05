from ritmelli.features.library.ops.played import played
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import Constant, State

LISTEN = Constant(30.0, "s", why="Playing this long counts a listen, as in v0.7.0.")
SHORT = Constant(
    0.8, "ratio", why="A short record counts once this part of it played, as in v0.7.0."
)


def listen_after(duration: float | None, /) -> float:
    return min(LISTEN, duration * SHORT) if duration else LISTEN


def listened(state: State, /) -> Record | None:
    library, track = state[LibraryState], state[PlaybackState].track
    if track is None or track.ref != library.listen_ref:
        return None
    record = played(state, track.ref)
    if record is None or 0.0 < library.listen_left <= listen_after(record.duration):
        return None
    return record
