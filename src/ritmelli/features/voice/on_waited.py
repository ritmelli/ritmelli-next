from dataclasses import replace

from ritmelli.features.voice.state import Pedal, VoiceState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.clock.effects import Waited


@on(Waited)
def waited(state: State, _event: Waited, /) -> Outcome[Result]:
    voice = state[VoiceState]
    match voice.pedal:
        case Pedal(step="ready") as pedal:
            voice = replace(voice, pedal=replace(pedal, step=None))
        case _:
            pass
    return Outcome(state.put(voice))
