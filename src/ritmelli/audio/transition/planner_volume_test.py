import pytest

from ritmelli.audio.core.splice import Splice
from ritmelli.audio.transition.beat_plan_test import no_rubber_band as no_rubber_band
from ritmelli.audio.transition.fade_plan_test import INTRO, OUT
from ritmelli.audio.transition.planner import Planned, plan
from ritmelli.audio.transition.planner_test import GENERATION, HARD, B, hard


def test_a_beat_plan_that_raises_crosses_by_volume_and_says_it_failed(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def raises(*_: object) -> str:
        raise ArithmeticError("the beat plan fell")

    monkeypatch.setattr("ritmelli.audio.transition.planner.on_beat", raises)
    planned = plan(HARD, 0.0, B, 0.0, Splice(25), GENERATION)
    assert planned == Planned(6975, 6945, 75, 0.75, 0.0, hard(99.75, 0.5, "failed"))
    assert "ArithmeticError: the beat plan fell" in capsys.readouterr().err


def test_a_beat_plan_ready_inside_its_headroom_crosses_by_volume() -> None:
    planned = plan(OUT, 0.0, INTRO, 0.0, Splice(3600), GENERATION, lambda: 23.0)
    assert isinstance(planned, Planned)
    p = planned.plan
    assert (planned.at_block, p.beat, p.at, p.reason) == (3046, False, 30.46, None)
