from ritmelli.features.autoplay.on_analysis_failed import analysis_failed
from ritmelli.features.autoplay.on_waited import waited
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.analysis.effects import AnalysisFailed, AnalyzeTrack
from ritmelli.ports.clock.effects import Wait, Waited
from ritmelli.sources.effects import Resolve

LANE = "autoplay.tempo"
LEFT = "youtube:left0000001"
MEASURING = State().put(AutoplayState(analyzing=LEFT))
RETRY = Waited(Wait(1.0, lane=LANE), "2026-01-01T00:00:00+00:00")


def test_a_video_that_left_the_deck_is_measured_once_the_planning_ends() -> None:
    planning = MEASURING.put(TransitionState(stage="planning"))
    analyze = AnalyzeTrack(LEFT, "https://a.example/s", 200.0, lane=LANE)
    stopped = AnalysisFailed(analyze, "stopped")
    again = (Wait(1.0, lane=LANE),)
    assert analysis_failed(planning, stopped) == Outcome(planning, effects=again)
    assert waited(planning, RETRY) == Outcome(planning, effects=again)
    asked = (Resolve(LEFT, lane=LANE),)
    assert waited(MEASURING, RETRY) == Outcome(MEASURING, effects=asked)
