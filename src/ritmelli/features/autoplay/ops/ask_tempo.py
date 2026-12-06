from dataclasses import replace

from ritmelli.features.autoplay.ops.unmeasured import unmeasured
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.autoplay.tuning import RETRY
from ritmelli.features.library.state import LibraryState
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, Result, State
from ritmelli.ports.clock.effects import Wait
from ritmelli.sources.effects import Resolve


def ask_tempo(state: State, /) -> Outcome[Result]:
    autoplay = state[AutoplayState]
    video = next(iter(unmeasured(state)), None)
    idle = state.put(replace(autoplay, analyzing=None))
    deck = state[PlaybackState]
    if not (autoplay.on and autoplay.settled and video and deck.track) or deck.starting:
        return Outcome(idle)
    library, transition = state[LibraryState], state[TransitionState]
    if library.analyzing is not None or transition.stage == "planning":
        return Outcome(idle, effects=(Wait(RETRY, lane="autoplay.tempo"),))
    asked = state.put(replace(autoplay, analyzing=video))
    return Outcome(asked, effects=(Resolve(video, lane="autoplay.tempo"),))
