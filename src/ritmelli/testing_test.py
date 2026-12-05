import importlib
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType

import pytest

from ritmelli.kernel import (
    Command,
    Outcome,
    Rejected,
    Role,
    State,
    command,
    message,
    slice_,
)
from ritmelli.testing import run, sent

VOLUME = """
from dataclasses import dataclass
from typing import Literal

from ritmelli.kernel import Command, Outcome, Rejected, Result, Role, State, command


@dataclass(frozen=True)
class VolumeSet(Result):
    level: float


@command(roles={Role.PC}, example={"step": "down"})
@dataclass(frozen=True)
class Volume(Command):
    level: float | None = None
    step: Literal["up", "down"] | None = None

    def apply(self, state: State, /) -> Outcome[VolumeSet]:
        level = {"up": 0.7}.get(self.step or "", self.level)
        if level is None:
            return Outcome(state, rejected=Rejected(KEY, name="volume"))
        return Outcome(state, result=VolumeSet(level))
"""
TEXTS = """
["volume.needs_level_or_step"]
en = "Send a level or a step."
pt = "Mande um nível ou um passo."
"""
NEEDS = '"volume.needs_level_or_step"'


@slice_
@dataclass(frozen=True)
class MixState:
    volume: float = 0.6


def volume(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, package: str, source: str
) -> ModuleType:
    mix = tmp_path / package / package / "features" / "mix"
    mix.mkdir(parents=True)
    (mix / "volume.py").write_text(source, "utf-8")
    (mix / "messages.toml").write_text(TEXTS, "utf-8")
    for folder in (mix, mix.parent, mix.parent.parent):
        (folder / "__init__.py").touch()
    monkeypatch.syspath_prepend(tmp_path / package)
    return importlib.import_module(f"{package}.features.mix.volume")


def test_run_takes_a_slice_or_a_state_and_applies_the_command(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    planted = volume(tmp_path, monkeypatch, "planted_run", VOLUME.replace("KEY", NEEDS))
    up = run(MixState(volume=0.5), planted.Volume(step="up"))
    level = run(State().put(MixState(volume=0.5)), planted.Volume(level=0.2))
    assert up.state == level.state == State().put(MixState(volume=0.5))
    assert (up.result, level.result) == (planted.VolumeSet(0.7), planted.VolumeSet(0.2))


def test_run_sends_the_command_through_the_codec_before_it_applies(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    down = VOLUME.replace('Literal["up", "down"]', 'Literal["down"]')
    planted = volume(tmp_path, monkeypatch, "planted_down", down.replace("KEY", NEEDS))
    wrong = message(
        "ritmelli.kernel", "kernel.bad_argument.reason.cannot_be", given='"up"'
    )
    assert run(MixState(), planted.Volume(step="up")) == Outcome(
        State().put(MixState()),
        rejected=Rejected("kernel.bad_argument", name="step", reason=wrong),
    )


def test_a_refusal_key_must_be_in_the_messages_of_its_feature_or_of_the_kernel(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    keys = {
        "needs": NEEDS,
        "kernel": '"kernel.not_implemented"',
        "nope": '"volume.nope"',
    }
    found = {
        name: volume(
            tmp_path, monkeypatch, f"planted_{name}", VOLUME.replace("KEY", key)
        )
        for name, key in keys.items()
    }
    product = run(MixState(), found["needs"].Volume()).rejected
    kernel = run(MixState(), found["kernel"].Volume()).rejected
    with pytest.raises(KeyError) as missing:
        run(MixState(), found["nope"].Volume())
    assert missing.value.args == ("volume.nope",)
    assert product == Rejected("volume.needs_level_or_step", name="volume")
    assert kernel == Rejected("kernel.not_implemented", name="volume")


def test_sent_sends_the_example_through_the_codec() -> None:
    @command(roles={Role.PC}, example={"steps": ["up", "up"]})
    @dataclass(frozen=True)
    class Volume(Command):
        steps: tuple[str, ...]

    assert sent(Volume) == Volume(steps=("up", "up"))


@pytest.mark.parametrize(
    ("example", "error"),
    [(None, "Telemetry is a shell"), ({"on": "yes"}, "Telemetry does not take")],
    ids=["a shell", "an example the codec refuses"],
)
def test_sent_names_a_command_whose_example_it_cannot_send(
    example: Mapping[str, object] | None, error: str
) -> None:
    @command(roles={Role.PC}, example=example)
    @dataclass(frozen=True)
    class Telemetry(Command):
        on: bool

    with pytest.raises(TypeError, match=error):
        sent(Telemetry)
