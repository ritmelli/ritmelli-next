from dataclasses import replace

from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.playback.state import Track
from ritmelli.features.queue.ops.drop_similar import drop_similar
from ritmelli.features.queue.ops.retire import VIDEO_KEY
from ritmelli.features.queue.ops.video_of import video_of
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import State


def follow(state: State, track: Track, /) -> State:
    video = video_of(state, track.ref, track.video)
    if VIDEO_KEY.fullmatch(video) and state[QueueState].played[-1:] != (video,):
        dropped = drop_similar(state)
        return dropped.put(replace(dropped[AutoplayState], found=()))
    return state
