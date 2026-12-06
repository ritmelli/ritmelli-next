from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.library.ops.played import played
from ritmelli.features.library.ops.video_left import video_left
from ritmelli.features.library.state import Tempo
from ritmelli.features.queue.ops.video_of import video_of
from ritmelli.kernel import State


def tempo_of(state: State, ref: str, /) -> Tempo | None:
    record = played(state, ref)
    if record is not None and record.tempo is not None:
        return record.tempo
    video = video_of(state, video_left(state, ref))
    measured = state[AutoplayState].analyzed
    return next((each.tempo for each in measured if each.ref == video), None)
