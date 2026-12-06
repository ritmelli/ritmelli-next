from ritmelli.features.autoplay.ops.left_out import left_out
from ritmelli.features.autoplay.ops.look_again import look_again
from ritmelli.features.autoplay.ops.order_by_tempo import order_by_tempo
from ritmelli.features.autoplay.ops.swap import swap
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.queue.ops.add_similar import add_similar
from ritmelli.features.queue.ops.next_changed import next_changed
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import Constant, Outcome, Result, State, on
from ritmelli.sources.effects import FindAlbumTrack, SimilarFound

AT_END = Constant(5, "entries", why="As many as v0.7.0 keeps at the end of the queue.")


@on(SimilarFound)
def similar_found(state: State, event: SimilarFound, /) -> Outcome[Result]:
    autoplay = state[AutoplayState]
    if not autoplay.on:
        return Outcome(state)
    out = left_out(state)
    fits = [each for each in event.tracks if each.hit.ref not in out]
    room = int(AT_END) - sum(entry.similar for entry in state[QueueState].items)
    added = fits[:room]
    known = {each.ref: each.track for each in autoplay.looked_up}
    failed = {each.hit.ref for each in autoplay.failed_lookups}
    clips = [each for each in added if each.kind != "song"]
    asked = tuple(
        FindAlbumTrack(each.hit, each.kind)
        for each in clips
        if each.hit.ref not in known and each.hit.ref not in failed
    )
    filled = add_similar(state, tuple(added))
    for each in clips:
        filled = swap(filled, each.hit.ref, known.get(each.hit.ref))
    filled = order_by_tempo(filled)
    looked: Outcome[Result] = Outcome(filled) if asked else look_again(filled)
    effects = (*asked, *looked.effects)
    return Outcome(looked.state, effects=effects, events=next_changed(state, filled))
