from ritmelli.kernel import Event
from ritmelli.ports.voice_changer import effects
from ritmelli.ports.voice_changer.mock import start_voice_changer, stop_voice_changer


def test_the_mock_measures_in_twelve_steps_only_a_start_with_no_pitch() -> None:
    measuring = effects.StartVoiceChanger("deep", None)
    events: list[Event] = []
    start_voice_changer(measuring, events.append)
    start_voice_changer(effects.StartVoiceChanger("high", 110.0), events.append)
    stop_voice_changer(effects.StopVoiceChanger(), events.append)
    assert events == [
        *(effects.VoiceChangerListening(measuring, n / 12) for n in range(1, 13)),
        effects.VoiceChangerMeasured(measuring, 112.0),
    ]
