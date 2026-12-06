from dataclasses import replace

from ritmelli.features.autoplay.ops.unmeasured import unmeasured
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.autoplay.tuning import RETRY
from ritmelli.features.library.ops.played import played
from ritmelli.features.library.state import AnalysisAsked, LibraryState
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.state import QueueState
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, Result, State
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import Resolve


def ask_tempo(state: State, /) -> Outcome[Result]:
    autoplay = state[AutoplayState]
    answered = {each.ref for each in autoplay.looked_up}
    answered |= {each.hit.ref for each in autoplay.failed_lookups}
    unanswered = {
        each.ref
        for each in state[QueueState].items
        if each.similar and each.kind != "song" and each.ref not in answered
    }
    ref = next((each for each in unmeasured(state) if each not in unanswered), None)
    idle = state.put(replace(autoplay, analyzing=None))
    deck = state[PlaybackState]
    if not (autoplay.on and autoplay.settled and ref and deck.track) or deck.starting:
        return Outcome(idle)
    library, transition = state[LibraryState], state[TransitionState]
    again = (Wait(RETRY, lane="autoplay.tempo"),)
    if library.analyzing is not None or transition.stage == "planning":
        return Outcome(idle, effects=again)
    record = played(state, ref)
    if record is not None:
        return Outcome(idle, effects=again, events=(AnalysisAsked(record),))
    asked = state.put(replace(autoplay, analyzing=ref))
    return Outcome(asked, effects=(Resolve(ref, lane="autoplay.tempo"),))
