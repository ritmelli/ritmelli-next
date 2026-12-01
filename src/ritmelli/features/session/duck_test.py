import json

from ritmelli.audio.effects import DuckMusic
from ritmelli.features.mix import state as mix
from ritmelli.features.session.duck import Duck, Ducked
from ritmelli.kernel import Outcome, Rejected, State
from ritmelli.ports.clock.effects import Wait
from ritmelli.testing import run

SENT = Duck(**json.loads(json.dumps(Duck.EXAMPLE)))
BEFORE = State().put(mix.MixState(ducked=mix.Duck(3.0, 30000)))


def test_the_example_replaces_the_duck_before_and_waits_in_its_lane_to_end() -> None:
    assert run(BEFORE, SENT) == Outcome(
        State().put(mix.MixState(ducked=mix.Duck(6.0, 2000))),
        effects=(DuckMusic(6.0, 2000), Wait(2.0, lane="mix.duck")),
        result=Ducked(mix.Duck(6.0, 2000)),
    )


def test_a_zero_ends_the_duck_with_no_wait_and_each_range_holds_its_ends() -> None:
    ended = [run(BEFORE, Duck(db, ms)) for db, ms in ((0.0, 30000), (40.0, 0))]
    assert ended == 2 * [
        Outcome(
            State().put(mix.MixState()),
            effects=(DuckMusic(0.0, 0),),
            result=Ducked(None),
        )
    ]


def test_past_either_range_it_refuses_and_changes_nothing() -> None:
    asked = ((-0.5, 1), (40.5, 1), (1.0, -1), (1.0, 30001))
    refused = [run(BEFORE, Duck(db, ms)) for db, ms in asked]
    assert refused == 4 * [
        Outcome(BEFORE, rejected=Rejected("session.duck_out_of_range"))
    ]
