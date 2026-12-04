from ritmelli.features.voice.on_voice_changer_measured import voice_changer_measured
from ritmelli.features.voice.state import Pedal, VoiceState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait
from ritmelli.ports.voice_changer.effects import StartVoiceChanger, VoiceChangerMeasured
from ritmelli.storage.effects import SaveSettings

VOICES = ("deep", "high")


def test_the_measure_saves_the_speaker_pitch_and_shows_ready_for_a_while() -> None:
    start = StartVoiceChanger("deep", None, lane="voice.changer")
    listening = VoiceState(
        effect="voice-changer", pedal=Pedal(VOICES, "listening", 1.0)
    )
    measured = voice_changer_measured(
        State().put(listening), VoiceChangerMeasured(start, 112.37)
    )
    ready = VoiceState(
        effect="voice-changer", pedal=Pedal(VOICES, "ready"), speaker_hz=112.4
    )
    assert measured == Outcome(
        State().put(ready),
        effects=(
            SaveSettings("voice.speaker_hz", 112.4),
            Wait(1.5, lane="voice.ready"),
        ),
    )
