import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import ritmelli.features
from ritmelli.kernel import Role
from ritmelli.kernel.command import discover
from ritmelli.kernel.contract import contract

UNKNOWN = 2


def caps(built: dict[str, Any], role: Role, /) -> list[str]:
    commands = built["commands"].items()
    return sorted(name for name, about in commands if role.value in about["roles"])


def _lines(entries: dict[str, dict[str, Any]]) -> str:
    text = ""
    for name, about in entries.items():
        pairs = ", ".join(f"{key} = {json.dumps(each)}" for key, each in about.items())
        text += f"{name} = {{{pairs}}}\n"
    return text


def catalog(built: dict[str, Any], /) -> dict[str, str]:
    tables: list[tuple[str, str, str]] = []
    for name, about in built["commands"].items():
        args = {f"args.{arg}": each for arg, each in about["args"].items()}
        roles = f"roles = {json.dumps(about['roles'])}\n"
        tables.append((about["feature"], f"command.{name}", roles + _lines(args)))
    for feature, fields in built["slices"].items():
        tables.append((feature, "slice", _lines(fields)))
    for feature, declared in built["types"].items():
        for name, fields in declared.items():
            tables.append((feature, f"type.{name}", _lines(fields)))
    texts: dict[str, list[str]] = {}
    for feature, header, body in sorted(tables):
        texts.setdefault(feature, []).append(f"[{header}]\n{body}")
    return {feature: "\n".join(each) for feature, each in texts.items()}


def main(args: Sequence[str]) -> int:
    built = contract(discover(ritmelli.features))
    match list(args):
        case ["--list"]:
            for name, about in sorted(built["commands"].items()):
                print(name, about["file"], " ".join(about["roles"]), sep="  ")
        case ["--catalog", folder]:
            Path(folder).mkdir(exist_ok=True)
            for feature, text in catalog(built).items():
                (Path(folder) / f"{feature}.toml").write_text(text, encoding="utf-8")
        case [file] if not file.startswith("--"):
            Path(file).write_text(json.dumps(built), encoding="utf-8")
        case _:
            return UNKNOWN
    return 0
