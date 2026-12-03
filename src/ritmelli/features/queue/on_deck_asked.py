from ritmelli.features.library.state import LibraryState
from ritmelli.features.playback.ops.load import load
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.ops.drop_similar import drop_similar
from ritmelli.features.queue.ops.retire import retire
from ritmelli.features.queue.ops.video_of import video_of
from ritmelli.features.queue.state import DeckAsked
from ritmelli.kernel import Outcome, Result, State, on


@on(DeckAsked)
def deck_asked(state: State, event: DeckAsked, /) -> Outcome[Result]:
    leaving, asked = state[PlaybackState].track, event.track.ref
    downloads = state[LibraryState].downloads
    fetched = {f"shelf:{each.record_id}": each.id for each in downloads}
    same = {asked, video_of(state, asked), fetched.get(asked)}
    kept = leaving is not None and leaving.ref in same
    retired, read = retire(state)
    left = state if kept else drop_similar(retired)
    state, resolve = load(left, event.track, event.start, event.repeat)
    return Outcome(state, effects=(*read, resolve))
