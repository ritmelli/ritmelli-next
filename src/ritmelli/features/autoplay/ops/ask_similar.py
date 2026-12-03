from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.ops.retire import VIDEO_KEY
from ritmelli.features.queue.ops.video_of import video_of
from ritmelli.kernel import Constant, State
from ritmelli.sources.effects import FindSimilar

COUNT = Constant(50, "tracks", why="One radio of YouTube Music, as v0.7.0 asks.")
SHORTEST = Constant(60.0, "s", why="A shorter track is a jingle: v0.7.0 left it out.")
LONGEST = Constant(600.0, "s", why="A longer one is an hour-long mix or a live.")


def ask_similar(state: State, /) -> tuple[FindSimilar, ...]:
    track = state[PlaybackState].track
    video = video_of(state, track.ref) if track else ""
    if not (state[AutoplayState].on and VIDEO_KEY.fullmatch(video)):
        return ()
    asked = FindSimilar(video, int(COUNT), SHORTEST, LONGEST, lane="autoplay.similar")
    return (asked,)
