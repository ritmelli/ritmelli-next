import queue
from collections.abc import Iterator
from typing import Any

import pytest

from ritmelli.ports.process.child import Child, open_child
from ritmelli.sources import children
from ritmelli.sources.children_test import asked, plant_child


@pytest.fixture(autouse=True)
def now(monkeypatch: pytest.MonkeyPatch) -> Iterator[list[float]]:
    moment = [0.0]
    monkeypatch.setattr(children, "clock", lambda: moment[0])
    yield moment
    children.close()


@pytest.mark.timeout(10)
def test_a_child_answers_40_requests_and_the_41st_goes_to_a_new_one(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    place = plant_child(monkeypatch)
    pids = {asked("echo")[0] for _ in range(40)}
    first = place["fake"].child
    assert len(pids) == 1
    assert asked("echo")[0] not in pids
    assert first.wait(1.0) == 0


@pytest.mark.timeout(5)
def test_a_child_3600_s_old_answers_and_one_3601_s_old_is_replaced(
    now: list[float], monkeypatch: pytest.MonkeyPatch
) -> None:
    plant_child(monkeypatch)
    pid = asked("echo")[0]
    now[0] = 3600.0
    assert asked("echo")[0] == pid
    now[0] = 3601.0
    assert asked("echo")[0] != pid


@pytest.mark.timeout(5)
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


@pytest.mark.timeout(10)
def test_warm_swaps_a_child_59_s_from_its_end_and_not_one_60_s_from_it(
    now: list[float], monkeypatch: pytest.MonkeyPatch
) -> None:
    plant_child(monkeypatch)
    pid = asked("echo")[0]
    now[0] = 3540.0
    children.warm("fake")
    assert asked("echo") == [pid, "echo", ["echo", "warm", "echo"]]
    now[0] = 3541.0
    children.warm("fake")
    assert asked("echo")[2] == ["warm", "echo"]


@pytest.mark.timeout(5)
def test_a_lookup_takes_a_warmed_reserve_that_ends_after_its_answer_and_is_replaced(
    now: list[float], monkeypatch: pytest.MonkeyPatch
) -> None:
    plant_child(monkeypatch)
    kept, opened = queue.SimpleQueue[children.LiveChild](), list[Child]()
    monkeypatch.setattr(children, "reserves", {"fake": kept})

    def spied(*args: Any) -> Child:
        opened.append(open_child(*args))
        return opened[-1]

    monkeypatch.setattr(children, "open_child", spied)
    children.warm("fake")
    warmed = kept.qsize()
    now[0] = 3601.0
    children.warm("fake")
    pid, _, seen = children.ask_reserve("fake", {"op": "echo"}, 1.0)
    rest = [kept.get(timeout=1.0) for _ in range(2)]
    *_, alone = children.ask_reserve("fake", {"op": "echo"}, 1.0)
    rest.append(kept.get(timeout=1.0))
    for live in rest:
        kept.put(live)
    children.close()
    assert (warmed, pid, seen, alone) == (2, opened[1].pid, ["warm", "echo"], ["echo"])
    assert opened[1].wait(1.0) is not None
    assert [live.child.wait(1.0) for live in rest] == [0, 0, 0]
