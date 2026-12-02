from dataclasses import replace

from ritmelli.features.voice.state import VoiceState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.win_volume.effects import MicVolumeRead


@on(MicVolumeRead)
def mic_volume_read(state: State, event: MicVolumeRead, /) -> Outcome[Result]:
    return Outcome(state.put(replace(state[VoiceState], mic_volume=event.level)))
