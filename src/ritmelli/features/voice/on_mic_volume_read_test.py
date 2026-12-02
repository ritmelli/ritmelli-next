from ritmelli.features.voice.on_mic_volume_read import mic_volume_read
from ritmelli.features.voice.state import VoiceState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.win_volume.effects import MicVolumeRead


def test_a_level_read_from_windows_becomes_the_voice_level_and_nothing_else() -> None:
    muted = State().put(VoiceState(muted=True))
    assert mic_volume_read(muted, MicVolumeRead(0.35)) == Outcome(
        State().put(VoiceState(mic_volume=0.35, muted=True))
    )
