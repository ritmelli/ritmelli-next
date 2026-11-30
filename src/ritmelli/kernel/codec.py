import json
import sys
from collections.abc import Mapping
from contextlib import suppress
from dataclasses import MISSING, asdict, fields, is_dataclass
from types import NoneType, UnionType
from typing import Any, ClassVar, Literal, Union, get_args, get_origin, get_type_hints

from ritmelli.kernel.command import Rejected
from ritmelli.kernel.message import Message, message
from ritmelli.kernel.state import LocalPath

type Json = str | int | float | bool | list[Json] | dict[str, Json] | None
LEAVES = (str, int, float, bool, NoneType, LocalPath, Message)


class Misfit(Exception): ...


def encode(value: object, /) -> str:
    return json.dumps(value, default=asdict)


def decode[T](kind: type[T], given: Mapping[str, Json], /) -> T | Rejected:
    try:
        return _object(kind, given, "")
    except Misfit as misfit:
        name, case, params = misfit.args
        return bad_argument(name, case, **params)


def bad_argument(name: str, case: str, /, **params: str) -> Rejected:
    why = message("ritmelli.kernel", f"kernel.bad_argument.reason.{case}", **params)
    return Rejected("kernel.bad_argument", name=name, reason=why)


def refuse_unknown(kind: type, where: str, /) -> None:
    for name, hint in get_type_hints(kind).items():
        if not _known(hint, where):
            raise TypeError(
                f"{where}: {kind.__name__}.{name} has a type the codec does not know."
                " Use str, int, float, bool, a Literal of texts, tuple[X, ...],"
                " a frozen dataclass, LocalPath, Message, or a union of them."
            )


def _object(kind: Any, given: Mapping[str, Json], path: str) -> Any:
    hints, own = get_type_hints(kind), {each.name: each for each in fields(kind)}
    if extra := sorted(given.keys() - own.keys()):
        raise Misfit(path + extra[0], "is_unknown", {})
    needed = {name for name, each in own.items() if each.default is MISSING}
    if missing := sorted(needed - given.keys()):
        raise Misfit(path + missing[0], "is_missing", {})
    return kind(**{k: _decode(hints[k], v, path + k) for k, v in given.items()})


def _decode(kind: Any, given: Json, name: str) -> object:
    origin, args = get_origin(kind), get_args(kind)
    if origin in (Union, UnionType):
        for each in args:
            with suppress(Misfit):
                return _decode(each, given, name)
    if origin is Literal and given in args:
        return given
    if origin is tuple and isinstance(given, list):
        return tuple(_decode(args[0], each, name) for each in given)
    if origin is Mapping and isinstance(given, dict):
        return {key: _decode(args[1], each, name) for key, each in given.items()}
    if is_dataclass(kind) and isinstance(given, dict):
        return _object(kind, given, f"{name}.")
    if origin is None and _fits(kind, given):
        return given
    raise Misfit(name, "cannot_be", {"given": json.dumps(given)})


def _fits(kind: Any, given: Json) -> bool:
    if isinstance(given, bool):
        return kind is bool
    if kind is float and isinstance(given, int | float):
        return abs(given) <= sys.float_info.max
    return isinstance(given, str if kind is LocalPath else kind)


def _known(kind: Any, where: str) -> bool:
    origin, args = get_origin(kind), get_args(kind)
    params = getattr(kind, "__dataclass_params__", None)
    if origin is Literal:
        return all(isinstance(each, str) for each in args)
    if origin in (Union, UnionType) or (origin is tuple and args[1:] == (...,)):
        return all(_known(each, where) for each in args if each is not ...)
    if params and kind is not Message:
        refuse_unknown(kind, where)
        return params.frozen
    return origin is ClassVar or kind in LEAVES
