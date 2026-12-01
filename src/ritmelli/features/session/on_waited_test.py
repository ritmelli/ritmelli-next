from ritmelli.features.mix.state import Duck, MixState
from ritmelli.features.session.on_waited import waited
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait, Waited


def test_the_end_of_the_wait_takes_the_duck_off() -> None:
    ducking = State().put(MixState(ducked=Duck(6.0, 2000)))
    ended = Waited(Wait(2.0, lane="mix.duck"), "2026-01-01T00:00:00+00:00")
    assert waited(ducking, ended) == Outcome(State().put(MixState()))
