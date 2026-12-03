from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.ops.add_similar import add_similar
from ritmelli.features.queue.ops.video_of import video_of
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import Constant, Outcome, Result, State, on
from ritmelli.sources.effects import SimilarFound

AT_END = Constant(5, "entries", why="As many as v0.7.0 keeps at the end of the queue.")


@on(SimilarFound)
def similar_found(state: State, event: SimilarFound, /) -> Outcome[Result]:
    autoplay, queue = state[AutoplayState], state[QueueState]
    if not autoplay.on:
        return Outcome(state)
    track = state[PlaybackState].track
    on_deck = (track,) if track else ()
    held = {video_of(state, each.ref) for each in (*queue.items, *on_deck)}
    left_out = {*autoplay.refused, *queue.played, *held}
    hits = [each.hit for each in event.tracks if each.hit.ref not in left_out]
    room = int(AT_END) - sum(entry.similar for entry in queue.items)
    return Outcome(add_similar(state, tuple(hits[:room])))
