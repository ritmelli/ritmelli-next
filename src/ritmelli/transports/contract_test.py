import importlib
import json
import sys
from pathlib import Path
from types import ModuleType

import pytest

from ritmelli.kernel import Role
from ritmelli.kernel.command import Registry, discover
from ritmelli.kernel.contract import contract
from ritmelli.transports import contract as mode
from ritmelli.transports.contract import caps, catalog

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
SHELL = """
from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command


@command(roles=ROLES, example=None)
@dataclass(frozen=True)
class NAME(Command):
    ARGS
"""
QUEUE = """[command.play_queued]
roles = ["pc", "remote"]
args.qid = {type = "str"}

[command.skip]
roles = ["pc", "phone", "remote"]

[slice]
items = {type = "tuple[Item, ...]", default = "()", shown = ["phone"]}

[type.Item]
qid = {type = "str"}
"""
LIST = """play_queued  features/queue/play_queued.py  pc remote
skip  features/queue/skip.py  pc phone remote
"""


@pytest.fixture
def registry(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Registry:
    package = f"planted_{tmp_path.name}"
    queue = tmp_path / package / "features" / "queue"
    queue.mkdir(parents=True)
    (queue / "state.py").write_text(STATE, "utf-8")
    for stem, name, roles, args in (
        ("play_queued", "PlayQueued", "{Role.PC, Role.REMOTE}", "qid: str"),
        ("skip", "Skip", "{Role.PC, Role.PHONE, Role.REMOTE}", "pass"),
    ):
        shell = SHELL.replace("ROLES", roles).replace("NAME", name)
        (queue / f"{stem}.py").write_text(shell.replace("ARGS", args), "utf-8")
    for folder in (queue, queue.parent, queue.parent.parent):
        (folder / "__init__.py").touch()
    monkeypatch.setattr(sys, "path", [str(tmp_path), *sys.path])
    found = discover(importlib.import_module(f"{package}.features"))

    def planted(_: ModuleType, /) -> Registry:
        return found

    monkeypatch.setattr(mode, "discover", planted)
    return found


def test_each_role_has_the_caps_of_its_commands(registry: Registry) -> None:
    made = contract(registry)
    assert caps(made, Role.PHONE) == ["skip"]
    assert caps(made, Role.REMOTE) == ["play_queued", "skip"]


def test_the_catalog_is_one_toml_text_per_feature(registry: Registry) -> None:
    assert catalog(contract(registry)) == {"queue": QUEUE}


def test_the_mode_writes_the_contract_the_list_or_the_catalog_over_the_last_one(
    registry: Registry, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    folder, file = tmp_path / "catalog", tmp_path / "contract.json"
    into = ["--catalog", str(folder)]
    assert [mode.main(each) for each in (["--list"], into, into)] == [0, 0, 0]
    assert [mode.main([str(file)]), mode.main(["--catalog"])] == [0, 2]
    assert capsys.readouterr().out == LIST
    assert [path.name for path in folder.iterdir()] == ["queue.toml"]
    assert (folder / "queue.toml").read_text("utf-8") == QUEUE
    assert json.loads(file.read_text("utf-8")) == contract(registry)
