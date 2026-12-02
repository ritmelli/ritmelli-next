from ritmelli.features.library.ops.played import played
from ritmelli.features.library.state import Record
from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import State


def loaded(state: State, /) -> Record | None:
    track = state[PlaybackState].track
    return None if track is None else played(state, track.ref)
