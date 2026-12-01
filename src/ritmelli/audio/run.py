from ritmelli.audio.effects import DrawWaveform, SendVoicePreset
from ritmelli.kernel import Emit, runs


@runs(SendVoicePreset, rail="sound")
def send_voice_preset(_effect: SendVoicePreset, _emit: Emit, /) -> None:
    raise RuntimeError("the sound is not started")


@runs(DrawWaveform, rail="general")
def draw_waveform(_effect: DrawWaveform, _emit: Emit, /) -> None:
    raise RuntimeError("the sound is not started")
