from ritmelli.audio.effects import (
    DuckMusic,
    MuteVoice,
    SendTestTone,
    SetAutoLevel,
    SetMonitor,
    SetMonitorGain,
    SetVoiceMonitor,
    SetVoiceMonitorGain,
)
from ritmelli.audio.mock import sent
from ritmelli.kernel import Effect, Event
from ritmelli.kernel.effect import executors


def test_the_mock_keeps_each_mix_and_voice_effect_and_emits_nothing() -> None:
    mixed: list[Effect] = [
        DuckMusic(6.0, 2000),
        SendTestTone(),
        SetMonitor(True),
        SetMonitorGain(0.5),
        SetAutoLevel(False),
        MuteVoice(True),
        SetVoiceMonitor(True),
        SetVoiceMonitorGain(0.3),
    ]
    found = executors("mock", ("ritmelli.audio",))
    events: list[Event] = []
    for effect in mixed:
        found[type(effect)].run(effect, events.append)
    assert (sent[-len(mixed) :], events) == (mixed, [])
