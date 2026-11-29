import copy

from ritmelli.kernel import Constant

WHY = "About 3 dB: the smallest change people call louder."


def test_a_constant_counts_as_a_float_and_cuts_as_an_int() -> None:
    step = Constant(1.4, "ratio", why=WHY)
    shown = Constant(2, "entries", why="The screen lists the last two.")
    assert 0.5 * step == 0.7
    copied = copy.deepcopy(step)
    assert (copied, copied.unit, copied.why) == (1.4, "ratio", WHY)
    assert ("q1", "q2", "q3")[-int(shown) :] == ("q2", "q3")
