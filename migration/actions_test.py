import judge
import judge_test
import pytest
from judge_test import NEW, OLD, Run

run = judge_test.run


def _script(name: str) -> str:
    text = (judge.SCRIPTS / f"{name}.toml").read_text("utf-8")
    return text.replace("hold_s = 1.0\n", "")


@pytest.mark.timeout(10)
def test_each_side_plays_the_entry_at_the_position_by_the_qid_it_reads(
    run: Run,
) -> None:
    played = {"play_queued": _script("play_queued")}
    assert run(OLD, NEW, played)[:2] == (0, "PASS play_queued\n")


@pytest.mark.timeout(10)
def test_each_side_sets_the_volume_and_shows_it(run: Run) -> None:
    assert run(OLD, NEW, {"volume": _script("volume")})[:2] == (0, "PASS volume\n")
