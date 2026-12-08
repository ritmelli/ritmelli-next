from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.ops.video_of import video_of
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import State


def left_out(state: State, /) -> set[str]:
    queue, track = state[QueueState], state[PlaybackState].track
    on_deck = (track,) if track else ()
    held = {video_of(state, each.ref, each.video) for each in (*queue.items, *on_deck)}
    return {*state[AutoplayState].refused, *queue.played, *held}
