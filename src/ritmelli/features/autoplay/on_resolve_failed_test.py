from ritmelli.features.autoplay.on_resolve_failed import resolve_failed
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import Resolve, ResolveFailed


def test_a_failed_try_with_another_left_asks_it_and_keeps_measuring_the_video() -> None:
    measuring = State().put(AutoplayState(analyzing="youtube:similar0001"))
    first = Resolve("youtube:similar0001", lane="autoplay.tempo")
    again = Resolve(first.ref, 2, 15.0, lane=first.lane)
    tried = ResolveFailed(first, "the youtube source quit without an answer", again)
    assert resolve_failed(measuring, tried) == Outcome(measuring, reply_on=again)
