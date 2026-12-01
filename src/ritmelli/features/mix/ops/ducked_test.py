from ritmelli.features.mix.ops.ducked import ducked
from ritmelli.features.mix.state import Duck, MixState
from ritmelli.kernel import State


def test_a_duck_above_zero_in_both_replaces_the_one_before_and_a_zero_ends_it() -> None:
    before = State().put(MixState(ducked=Duck(6.0, 2000)))
    ends = [ducked(before, db, ms) for db, ms in ((0.0, 1), (0.5, 0))]
    assert ducked(before, 0.5, 1) == State().put(MixState(ducked=Duck(0.5, 1)))
    assert ends == 2 * [State().put(MixState())]
