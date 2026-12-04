from dataclasses import replace

from ritmelli.audio.effects import DeckHandedOver
from ritmelli.features.autoplay.state import SimilarAsked
from ritmelli.features.library.ops.stopped_at import stopped_at
from ritmelli.features.playback.ops.handed import handed
from ritmelli.features.playback.ops.positioned import positioned
from ritmelli.features.playback.state import Track
from ritmelli.features.queue.ops.follow import follow
from ritmelli.features.queue.ops.retire import retire
from ritmelli.features.queue.ops.take import take
from ritmelli.features.transition.state import Armed, TransitionState
from ritmelli.kernel import Outcome, Result, State, on


@on(DeckHandedOver)
def deck_handed_over(state: State, event: DeckHandedOver, /) -> Outcome[Result]:
    match state[TransitionState].armed, positioned(state):
        case Armed(entry=entry, plan=plan) as armed, Track(ref=out_ref) if (
            entry.qid == event.of.qid
        ):
            pass
        case _:
            return Outcome(state)
    armed_track = Track(
        entry.ref, entry.title, entry.duration, entry.channel, entry.thumb
    )
    state, track = take(state, entry.qid) or (state, armed_track)
    state, _ = retire(state)
    state, save = stopped_at(state, out_ref, event.out_seconds)
    if not entry.similar:
        state = follow(state, track.ref)
    played = handed(state, track, event.frame, event.seconds)
    overlap = TransitionState(done=plan, stage="overlap", armed=armed)
    return replace(
        played,
        state=played.state.put(overlap),
        effects=(*played.effects, *save),
        events=(*played.events, SimilarAsked()),
    )
