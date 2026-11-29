import importlib
import sys
from dataclasses import FrozenInstanceError, asdict, dataclass
from pathlib import Path
from types import ModuleType

import pytest

from ritmelli.kernel import (
    Command,
    Effect,
    Outcome,
    Rejected,
    Result,
    Role,
    State,
    command,
)
from ritmelli.kernel.command import discover

QUEUE_STATE = """
from dataclasses import dataclass

from ritmelli.kernel import slice_


@slice_
@dataclass(frozen=True)
class QueueState:
    items: tuple[str, ...] = ()
"""
PLAY_QUEUED = """
from dataclasses import dataclass

from ritmelli.kernel import Command, Outcome, Result, Role, State, command

from .state import QueueState


@command(roles={Role.PC, Role.REMOTE}, example={"qid": "q1"})
@dataclass(frozen=True)
class PlayQueued(Command):
    qid: str

    @property
    def first(self) -> bool:
        return self.qid == "q1"

    def apply(self, state: State, /) -> Outcome[Result]:
        return Outcome(state.put(state[QueueState]))
"""
SKIP = """
from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC}, example=None)
@dataclass(frozen=True)
class Skip(Command):
    pass
"""
NOTHING = (
    "features/queue/helpers.py declares no command, reaction, state or ops."
    " A feature folder holds commands, their <command>_test.py, on_<event> files,"
    " state.py, ops/, tuning.py and messages.toml."
    " If the rules no longer fit, this is two features."
)


@dataclass(frozen=True)
class Done(Result):
    n: int


def features(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, package: str, files: dict[str, str]
) -> ModuleType:
    root = tmp_path / package / "features"
    for name, source in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(source, "utf-8")
    for folder in (p for p in [root.parent, root, *root.rglob("*")] if p.is_dir()):
        (folder / "__init__.py").touch()
    monkeypatch.setattr(sys, "path", [str(tmp_path), *sys.path])
    return importlib.import_module(f"{package}.features")


def test_the_commands_and_slices_of_a_package_are_found_by_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    files = {
        "queue/state.py": QUEUE_STATE,
        "queue/play_queued.py": PLAY_QUEUED,
        "queue/play_queued_test.py": "",
        "queue/play_queued_measure.py": "",
        "queue/tuning.py": "",
        "queue/ops/advance.py": "",
    }
    registry = discover(features(tmp_path, monkeypatch, "planted_found", files))
    play = registry.commands["play_queued"]
    assert (play.ROLES, play.EXAMPLE) == ({Role.PC, Role.REMOTE}, {"qid": "q1"})
    assert [kind.__name__ for kind in registry.slices] == ["QueueState"]
    assert Command.TIMEOUT == 10.0


def test_a_command_is_named_for_its_file_and_one_file_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    copied = {"queue/next.py": SKIP, "queue/skip.py": SKIP}
    renamed = features(tmp_path, monkeypatch, "planted_renamed", copied)
    twice = {"playback/skip.py": SKIP, "queue/skip.py": SKIP}
    with pytest.raises(TypeError) as wrong:
        discover(renamed)
    with pytest.raises(TypeError) as again:
        discover(features(tmp_path, monkeypatch, "planted_twice", twice))
    assert str(wrong.value) == (
        "features/queue/next.py: Skip is not Next."
        " Rename it to Next, or move it to a file named for it."
    )
    assert str(again.value) == (
        "features/queue/skip.py: command 'skip' is also declared in"
        " features/playback/skip.py. One name, one file. Rename one of them."
    )


def test_a_feature_module_that_declares_nothing_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    helpers = {"queue/helpers.py": "def shuffle() -> None: ...\n"}
    bare = {
        "queue/skip.py": SKIP.replace("@command(roles={Role.PC}, example=None)", "")
    }
    with pytest.raises(TypeError) as refused:
        discover(features(tmp_path, monkeypatch, "planted_helpers", helpers))
    with pytest.raises(TypeError) as undecorated:
        discover(features(tmp_path, monkeypatch, "planted_bare", bare))
    assert str(refused.value) == NOTHING
    assert (
        str(undecorated.value) == "features/queue/skip.py: Skip needs @command over it."
    )


def test_a_command_that_is_not_itself_a_frozen_dataclass_is_refused() -> None:
    with pytest.raises(TypeError) as refused:

        @command(roles={Role.PC}, example=None)
        class Play(Command):
            qid: str

    assert str(refused.value) == (
        "kernel/command_test.py: Play is not a frozen dataclass."
        " Write @dataclass(frozen=True) right under @command."
    )


def test_a_command_types_each_argument_and_a_filled_one_has_an_example() -> None:
    with pytest.raises(TypeError) as untyped:

        @command(roles={Role.PC}, example={"step": "up"})
        @dataclass(frozen=True)
        class Volume(Command):
            step = None

    with pytest.raises(TypeError) as filled:

        @command(roles={Role.PC}, example=None)
        @dataclass(frozen=True)
        class Skip(Command):
            def apply(self, state: State, /) -> Outcome[Result]:
                return Outcome(state)

    assert str(untyped.value) == (
        "kernel/command_test.py: Volume.step has no type annotation."
        " The contract is built from the annotations. Write the type."
    )
    assert str(filled.value) == (
        "kernel/command_test.py: Skip has an apply: write its example in @command."
    )


def test_an_outcome_carries_a_result_a_refusal_or_what_its_reply_waits_on() -> None:
    refusal = Rejected("queue.play_failed", title="One", reason="gone")
    done = Outcome(State(), effects=(Effect(),), result=Done(n=1), rejected=refusal)
    assert Outcome(State(), reply_on=Effect()).reply_on == Effect()
    assert asdict(refusal) == {
        "key": "queue.play_failed",
        "params": {"title": "One", "reason": "gone"},
    }
    with pytest.raises(FrozenInstanceError):
        delattr(done, "state")
    with pytest.raises(FrozenInstanceError):
        delattr(refusal, "key")
