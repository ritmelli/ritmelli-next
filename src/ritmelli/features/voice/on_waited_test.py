from ritmelli.features.voice.on_waited import waited
from ritmelli.features.voice.state import Pedal, VoiceState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait, Waited

VOICES = ("deep", "high")


def test_the_end_of_the_wait_takes_ready_off_and_leaves_another_step() -> None:
    ended = Waited(Wait(1.5, lane="voice.ready"), "2026-01-01T00:00:02+00:00")
    ready = State().put(VoiceState(pedal=Pedal(VOICES, "ready")))
    listening = State().put(VoiceState(pedal=Pedal(VOICES, "listening", 0.5)))
    assert waited(ready, ended) == Outcome(State().put(VoiceState(pedal=Pedal(VOICES))))
    assert waited(listening, ended) == Outcome(listening)
