from pathlib import Path
from types import ModuleType

import pytest

from ritmelli.kernel.command import Registry, discover
from ritmelli.kernel.command_test import features
from ritmelli.transports import contract as mode

NOW_PLAYING = """
from dataclasses import dataclass
from typing import Literal

from ritmelli.kernel import Message, Role, shown, slice_


@dataclass(frozen=True)
class Track:
    ref: str
    duration: float | None = None


@slice_
@dataclass(frozen=True)
class NowPlayingState:
    track: Track | None = shown(None, to={Role.PHONE})
    status: Literal["idle", "paused"] = shown("idle", to={Role.PHONE})
    error: Message | None = shown(None, to={Role.REMOTE})
"""
QUEUE = """
from dataclasses import dataclass

from ritmelli.kernel import Role, shown, slice_

from ..now_playing.state import Track


@slice_
@dataclass(frozen=True)
class QueueState:
    history: tuple[Track, ...] = ()
    order: tuple[int | None, ...] = shown((), to={Role.PHONE})
"""
TWICE = """
from dataclasses import dataclass

from ritmelli.kernel import slice_


@dataclass(frozen=True)
class Track:
    qid: str


@slice_
@dataclass(frozen=True)
class QueueState:
    items: tuple[Track, ...] = ()
"""
MOVE = """
from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC}, example=None)
@dataclass(frozen=True)
class Move(Command):
    qid: str
    on_top: bool = False
"""
TYPES = """
export interface Commands {
  move: {args: {qid: string; on_top?: boolean}};
}

export interface State {
  readonly now_playing?: {readonly track: NowPlayingTrack | null; readonly status: "idle" | "paused"; readonly error?: Message | null};
  readonly queue?: {readonly history?: readonly NowPlayingTrack[]; readonly order: readonly (number | null)[]};
}

export interface NowPlayingTrack {readonly ref: string; readonly duration: number | null}
"""


def planted(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, queue: str) -> None:
    files = {
        "now_playing/state.py": NOW_PLAYING,
        "queue/state.py": queue,
        "queue/move.py": MOVE,
    }
    found = discover(features(tmp_path, monkeypatch, f"typed_{tmp_path.name}", files))

    def given(_: ModuleType, /) -> Registry:
        return found

    monkeypatch.setattr(mode, "discover", given)


def test_each_form_of_the_contract_becomes_typescript_and_a_reference_names_its_feature(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    planted(tmp_path, monkeypatch, QUEUE)
    file = tmp_path / "contract.d.ts"
    assert mode.main(["--types", str(file)]) == 0
    assert file.read_text("utf-8") == mode.MESSAGE + TYPES


def test_a_type_name_two_features_declare_writes_nothing_and_names_both(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    planted(tmp_path, monkeypatch, TWICE)
    file = tmp_path / "contract.d.ts"
    assert mode.main(["--types", str(file)]) == 1
    said = "Track is declared in now_playing and queue: rename one\n"
    assert (capsys.readouterr().out, file.exists()) == (said, False)
