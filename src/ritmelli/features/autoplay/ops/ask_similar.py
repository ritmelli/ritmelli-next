from ritmelli.features.autoplay.ops.next_hour import left_to_add
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.autoplay.tuning import AT_END
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.ops.retire import VIDEO_KEY
from ritmelli.features.queue.ops.video_of import video_of
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import Constant, State
from ritmelli.sources.effects import FindSimilar

COUNT = Constant(50, "tracks", why="One radio of YouTube Music, as v0.7.0 asks.")
SHORTEST = Constant(60.0, "s", why="A shorter track is a jingle: v0.7.0 left it out.")
LONGEST = Constant(600.0, "s", why="A longer one is an hour-long mix or a live.")


def deck_video(state: State, /) -> str | None:
    track = state[PlaybackState].track
    video = video_of(state, track.ref, track.video) if track else ""
    return video if state[AutoplayState].on and VIDEO_KEY.fullmatch(video) else None


def ask_similar(state: State, /) -> tuple[FindSimilar, ...]:
    video = deck_video(state)
    queued = sum(each.similar for each in state[QueueState].items)
    if video is None or queued >= int(AT_END) or left_to_add(state):
        return ()
    return (FindSimilar(video, int(COUNT), SHORTEST, LONGEST, lane="autoplay.similar"),)
