from ritmelli.kernel import Emit, runs
from ritmelli.ports.voice_changer.effects import (
    StartVoiceChanger,
    StopVoiceChanger,
    VoiceChangerListening,
    VoiceChangerMeasured,
)

LISTENING_STEPS = 12
MEASURED_HZ = 112.0


@runs(StartVoiceChanger, rail="general")
def start_voice_changer(effect: StartVoiceChanger, emit: Emit, /) -> None:
    if effect.speaker_hz is None:
        for step in range(1, LISTENING_STEPS + 1):
            emit(VoiceChangerListening(effect, step / LISTENING_STEPS))
        emit(VoiceChangerMeasured(effect, MEASURED_HZ))


@runs(StopVoiceChanger, rail="general")
def stop_voice_changer(_effect: StopVoiceChanger, _emit: Emit, /) -> None:
    pass
