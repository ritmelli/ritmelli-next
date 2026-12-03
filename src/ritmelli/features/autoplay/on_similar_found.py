from ritmelli.features.autoplay.state import AutoplayState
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
    queued = {video_of(state, entry.ref) for entry in queue.items}
    left_out = {*autoplay.refused, *queue.played, *queued}
    hits = [each.hit for each in event.tracks if each.hit.ref not in left_out]
    room = int(AT_END) - sum(entry.similar for entry in queue.items)
    return Outcome(add_similar(state, tuple(hits[:room])))
