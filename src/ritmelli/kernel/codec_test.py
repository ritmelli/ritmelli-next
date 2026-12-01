import importlib
import json
import sys
from dataclasses import dataclass, make_dataclass
from pathlib import Path
from typing import Literal

import pytest

from ritmelli.kernel import (
    Command,
    LocalPath,
    Message,
    Rejected,
    Role,
    command,
    slice_,
)
from ritmelli.kernel.codec import decode, encode, refuse_unknown
from ritmelli.kernel.command import discover

UNKNOWN = (
    " has a type the codec does not know. Use str, int, float, bool, a Literal of"
    " texts, tuple[X, ...], a frozen dataclass, LocalPath, Message, or a union of them."
)
PLANTED = """
from dataclasses import dataclass

from ritmelli.kernel import Command, Role, command, slice_


@DECORATOR
@dataclass(frozen=True)
class CLASS:
    counts: dict[str, int]
"""
SENT = (
    '{"tracks": [{"title": "One", "path": "music/one.mp3"}], "count": 2, "loud": true,'
    ' "error": {"key": "queue.play_failed", "params": {"title": "One", "reason":'
    ' {"key": "queue.refused", "params": {}, "text": "the source refused it"}},'
    ' "text": "Could not play One: the source refused it"}}'
)


@command(roles={Role.PC, Role.PHONE, Role.REMOTE}, example={"step": "down"})
@dataclass(frozen=True)
class Volume(Command):
    level: float | None = None
    step: Literal["up", "down"] | None = None


@dataclass(frozen=True)
class Track:
    title: str
    path: LocalPath


@slice_
@dataclass(frozen=True)
class ShelfState:
    tracks: tuple[Track, ...] = ()
    count: int = 0
    loud: bool = False
    error: Message | None = None


def test_a_slice_goes_out_as_json_and_comes_back_equal() -> None:
    gone = Message("queue.refused", {}, "the source refused it")
    text = "Could not play One: the source refused it"
    error = Message("queue.play_failed", {"title": "One", "reason": gone}, text)
    shelf = ShelfState((Track("One", LocalPath("music/one.mp3")),), 2, True, error)
    assert encode(shelf) == SENT
    assert decode(ShelfState, json.loads(SENT)) == shelf


def test_a_float_takes_ints_and_the_largest() -> None:
    given = ({"level": 1}, {"level": sys.float_info.max})
    assert [decode(Volume, each) for each in given] == [
        Volume(level=1),
        Volume(level=sys.float_info.max),
    ]


def test_each_wrong_argument_is_refused_by_name_and_the_text_says_why() -> None:
    volumes = (
        '{"step": "sideways"}',
        '{"level": "x"}',
        '{"level": true}',
        '{"level": NaN}',
        '{"level": Infinity}',
        '{"extra": 1}',
    )
    shelves = (
        '{"count": true}',
        '{"count": 5.0}',
        '{"tracks": [{"title": "One"}]}',
        '{"tracks": [{"title": "One", "path": "p", "size": 1}]}',
    )
    got = [decode(Volume, json.loads(each)) for each in volumes]
    got += [decode(ShelfState, json.loads(each)) for each in shelves]
    cannot_be = "kernel.bad_argument.reason.cannot_be"
    unknown = Message("kernel.bad_argument.reason.is_unknown", {}, "is unknown")
    missing = Message("kernel.bad_argument.reason.is_missing", {}, "is missing")
    assert got == [
        Rejected("kernel.bad_argument", name=name, reason=reason)
        for name, reason in (
            (
                "step",
                Message(cannot_be, {"given": '"sideways"'}, 'cannot be "sideways"'),
            ),
            ("level", Message(cannot_be, {"given": '"x"'}, 'cannot be "x"')),
            ("level", Message(cannot_be, {"given": "true"}, "cannot be true")),
            ("level", Message(cannot_be, {"given": "NaN"}, "cannot be NaN")),
            ("level", Message(cannot_be, {"given": "Infinity"}, "cannot be Infinity")),
            ("extra", unknown),
            ("count", Message(cannot_be, {"given": "true"}, "cannot be true")),
            ("count", Message(cannot_be, {"given": "5.0"}, "cannot be 5.0")),
            ("tracks.path", missing),
            ("tracks.size", unknown),
        )
    ]


def test_the_start_refuses_a_command_or_slice_of_a_type_the_codec_does_not_know(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    weigh = ("command(roles={Role.PC}, example=None)", "Weigh(Command)")
    for name, (decorator, kind) in {
        "weigh": weigh,
        "tally": ("slice_", "TallyState"),
    }.items():
        mix = tmp_path / f"planted_{name}" / "features" / "mix"
        mix.mkdir(parents=True)
        source = PLANTED.replace("DECORATOR", decorator).replace("CLASS", kind)
        (mix / f"{name}.py").write_text(source, "utf-8")
        for folder in (mix, mix.parent, mix.parent.parent):
            (folder / "__init__.py").touch()
    monkeypatch.syspath_prepend(tmp_path)
    with pytest.raises(TypeError) as of_command:
        discover(importlib.import_module("planted_weigh.features"))
    with pytest.raises(TypeError) as of_slice:
        discover(importlib.import_module("planted_tally.features"))
    assert str(of_command.value) == f"features/mix/weigh.py: Weigh.counts{UNKNOWN}"
    assert str(of_slice.value) == f"features/mix/tally.py: TallyState.counts{UNKNOWN}"


def test_the_codec_knows_its_types_and_no_other() -> None:
    loose = make_dataclass("Loose", [("n", int)])
    inner = make_dataclass("Inner", [("counts", dict[str, int] | None)], frozen=True)
    kinds = (
        make_dataclass("Odd", [("numbered", Literal[1, 2])], frozen=True),
        make_dataclass("Pair", [("both", tuple[str, int])], frozen=True),
        make_dataclass("Maybe", [("inner", inner)], frozen=True),
        make_dataclass("Nested", [("loose", loose)], frozen=True),
    )
    texts: list[str] = []
    for kind in kinds:
        with pytest.raises(TypeError) as unknown:
            refuse_unknown(kind, "here")
        texts.append(str(unknown.value))
    refuse_unknown(Volume, "here")
    refuse_unknown(ShelfState, "here")
    assert texts == [
        f"here: {name}{UNKNOWN}"
        for name in ("Odd.numbered", "Pair.both", "Inner.counts", "Nested.loose")
    ]
