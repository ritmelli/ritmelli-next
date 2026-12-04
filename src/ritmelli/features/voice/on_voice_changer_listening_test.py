import pytest

from ritmelli.features.voice.on_voice_changer_listening import voice_changer_listening
from ritmelli.features.voice.state import Pedal, VoiceState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.voice_changer.effects import (
    StartVoiceChanger,
    VoiceChangerListening,
)

VOICES = ("deep", "high")
START = StartVoiceChanger("deep", None, lane="voice.changer")


@pytest.mark.parametrize(
    ("progress", "shown"),
    [(0.083, 0.083), (0.95, 0.917), (1.2, 1.0), (-0.2, 0.0)],
)
def test_the_progress_goes_to_the_nearest_twelfth_from_0_to_1(
    progress: float, shown: float
) -> None:
    said = VoiceState(effect="voice-changer", pedal=Pedal(VOICES, "say"))
    heard = voice_changer_listening(
        State().put(said), VoiceChangerListening(START, progress)
    )
    listening = VoiceState(
        effect="voice-changer", pedal=Pedal(VOICES, "listening", shown)
    )
    assert heard == Outcome(State().put(listening))
