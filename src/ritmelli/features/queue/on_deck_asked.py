from ritmelli.features.playback.ops.load import load
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.ops.retire import retire
from ritmelli.features.queue.ops.video_of import video_of
from ritmelli.features.queue.state import DeckAsked
from ritmelli.kernel import Outcome, Result, State, on


@on(DeckAsked)
def deck_asked(state: State, event: DeckAsked, /) -> Outcome[Result]:
    leaving = state[PlaybackState].track
    video = video_of(state, event.track.ref)
    same = leaving is not None and video_of(state, leaving.ref) == video
    left = state if same else retire(state)
    state, resolve = load(left, event.track, event.start, event.repeat)
    return Outcome(state, effects=(resolve,))
