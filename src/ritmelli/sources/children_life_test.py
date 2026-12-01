from collections.abc import Iterator

import pytest

from ritmelli.sources import children
from ritmelli.sources.children_test import asked, plant_child


@pytest.fixture(autouse=True)
def now(monkeypatch: pytest.MonkeyPatch) -> Iterator[list[float]]:
    moment = [0.0]
    monkeypatch.setattr(children, "clock", lambda: moment[0])
    yield moment
    children.close()


def test_a_child_answers_40_requests_and_the_41st_goes_to_a_new_one(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    place = plant_child(monkeypatch)
    pids = {asked("echo")[0] for _ in range(40)}
    first = place["fake"].child
    assert len(pids) == 1
    assert asked("echo")[0] not in pids
    assert first.wait(1.0) == 0


def test_a_child_3600_s_old_answers_and_one_3601_s_old_is_replaced(
    now: list[float], monkeypatch: pytest.MonkeyPatch
) -> None:
    place = plant_child(monkeypatch)
    pid = asked("echo")[0]
    first = place["fake"].child
    now[0] = 3600.0
    assert asked("echo")[0] == pid
    now[0] = 3601.0
    assert asked("echo")[0] != pid
    assert first.wait(1.0) == 0


def test_warm_reaches_a_child_idle_for_more_than_180_s(
    now: list[float], monkeypatch: pytest.MonkeyPatch
) -> None:
    plant_child(monkeypatch)
    asked("echo")
    now[0] = 100.0
    asked("echo")
    now[0] = 280.0
    children.warm("fake")
    assert asked("echo")[2] == ["echo", "echo", "echo"]
    now[0] = 461.0
    children.warm("fake")
    assert asked("echo")[2] == ["echo", "echo", "echo", "warm", "echo"]


def test_warm_swaps_a_child_59_s_from_its_end_and_not_one_60_s_from_it(
    now: list[float], monkeypatch: pytest.MonkeyPatch
) -> None:
    place = plant_child(monkeypatch)
    pid = asked("echo")[0]
    first = place["fake"].child
    now[0] = 3540.0
    children.warm("fake")
    assert asked("echo") == [pid, "echo", ["echo", "warm", "echo"]]
    now[0] = 3541.0
    children.warm("fake")
    assert asked("echo")[2] == ["warm", "echo"]
    assert first.wait(1.0) == 0
