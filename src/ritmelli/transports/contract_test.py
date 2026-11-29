import json
from pathlib import Path
from types import ModuleType

import pytest

from ritmelli.kernel import Role
from ritmelli.kernel.command import Registry, discover
from ritmelli.kernel.command_test import features
from ritmelli.kernel.contract import contract
from ritmelli.transports import contract as mode
from ritmelli.transports.contract import caps

STATE = """
from dataclasses import dataclass

from ritmelli.kernel import Role, shown, slice_


@dataclass(frozen=True)
class Item:
    qid: str


@slice_
@dataclass(frozen=True)
class QueueState:
    items: tuple[Item, ...] = shown((), to={Role.PHONE})
"""
PLAY_QUEUED = """
from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles={Role.PC, Role.PHONE}, example=None)
@dataclass(frozen=True)
class PlayQueued(Command):
    qid: str
"""
QUEUE = """[command.play_queued]
roles = ["pc", "phone"]
args.qid = {type = "str"}

[slice]
items = {type = "tuple[Item, ...]", default = "()", shown = ["phone"]}

[type.Item]
qid = {type = "str"}
"""
LIST = """play_queued  features/queue/play_queued.py  pc phone
"""


@pytest.fixture
def registry(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Registry:
    files = {"queue/state.py": STATE, "queue/play_queued.py": PLAY_QUEUED}
    found = discover(features(tmp_path, monkeypatch, f"planted_{tmp_path.name}", files))

    def planted(_: ModuleType, /) -> Registry:
        return found

    monkeypatch.setattr(mode, "discover", planted)
    return found


def test_each_role_has_the_caps_of_its_commands(registry: Registry) -> None:
    assert caps(contract(registry), Role.PHONE) == ["play_queued"]


def test_the_mode_writes_the_contract_the_list_or_the_catalog(
    registry: Registry, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    file = tmp_path / "contract.json"
    assert [mode.main(["--list"]), mode.main(["--catalog", str(tmp_path)])] == [0, 0]
    assert [mode.main([str(file)]), mode.main(["--catalog"])] == [0, 2]
    assert capsys.readouterr().out == LIST
    assert (tmp_path / "queue.toml").read_bytes() == QUEUE.encode()
    assert json.loads(file.read_text("utf-8")) == contract(registry)
