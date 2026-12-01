import shutil
import time
from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import judge
import judge_test
import new
import old
import pytest
from judge_test import NEW, OLD, SKIP, Run

run = judge_test.run

type Side = tuple[Callable[..., object], dict[str, Callable[[Any, Any], object]]]

IGNORED: dict[str, Callable[[Any, Any], object]] = {
    "skip": lambda _, __: SimpleNamespace(status=200, read=lambda: b"{}")
}
START = {"deck.title": "One", "deck.status": "playing", "queue.titles": ["Two"]}
STILL = 'deck.title="One" expected "Two" in 1 s'
CASES: dict[str, tuple[dict[str, Side], str]] = {
    "the new side ignores it": ({"new": (new.look, IGNORED)}, f"new {STILL}"),
    "both sides ignore it": (
        {"old": (old.look, IGNORED), "new": (new.look, IGNORED)},
        f"old {STILL}",
    ),
    "both sides see only the start": (
        {
            "old": (lambda *_: START, old.ACTIONS),
            "new": (lambda *_: START, new.ACTIONS),
        },
        f"old {STILL}",
    ),
    "the old side answers 500": (
        {"old": (old.look, {"skip": lambda _, __: SimpleNamespace(status=500)})},
        "old replied 500",
    ),
}


@pytest.mark.timeout(10)
@pytest.mark.parametrize("case", CASES)
def test_a_side_that_ignores_the_action_or_answers_it_otherwise_fails(
    run: Run, monkeypatch: pytest.MonkeyPatch, case: str
) -> None:
    sides, said = CASES[case]
    slept: list[float] = []

    def briefly(seconds: float) -> None:
        slept.append(seconds)
        time.sleep(0.001)

    for name, side in sides.items():
        monkeypatch.setitem(judge.SIDES, name, side)
    monkeypatch.setattr(judge, "READ_TIMEOUT", judge.READ_TIMEOUT / 10)
    clock = SimpleNamespace(sleep=briefly, monotonic=lambda: sum(slept))
    monkeypatch.setattr(judge, "time", clock)
    assert run(OLD, NEW, {"skip": SKIP})[:2] == (1, f"FAIL skip step 1: {said}\n")


@pytest.mark.timeout(10)
def test_a_state_that_does_not_hold_fails(
    run: Run, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    shown = 'seen = {"track": DECK[0] and {"title": DECK[0]}, "status": DECK[1]}'
    ends = f'{shown}; DECK[1] = DECK[1].replace("playing", "ended")'
    shutil.copy(judge.SCRIPTS / "skip.toml", tmp_path)
    monkeypatch.setattr(judge, "SCRIPTS", tmp_path)
    said = 'FAIL skip step 1: old deck.status="ended" expected "playing" for 1 s\n'
    assert run(OLD.replace(shown, ends), NEW, {})[:2] == (1, said)


@pytest.mark.timeout(15)
def test_scripts_in_a_row_keep_apart_and_a_step_with_no_expect_is_refused(
    run: Run,
) -> None:
    step = '[[step]]\naction = "skip"\n'
    empty, bare = f"{SKIP}{step}expect = {{}}\n", f"{SKIP}{step}"
    said = "PASS a\nPASS b\nFAIL c step 4: no expect\nFAIL d step 4: no expect\n"
    scripts = {"a": SKIP, "b": SKIP, "c": empty, "d": bare}
    assert run(OLD, NEW, scripts)[:2] == (1, said)
