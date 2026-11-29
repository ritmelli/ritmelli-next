import ast
from pathlib import Path

import local_hides_module_function as rule
import pytest

OCCURRENCES = {
    "#158": (
        2,
        """\
def wrong(files: list[str], length: Callable[[str], int]) -> list[str]:
    LOCAL = max(map(length, files), default=0)
    return [f"the file has {LOCAL} lines"]


def lines(data: bytes) -> int:
    return len(data.splitlines())


def main(head: str) -> int:
    def length(name: str) -> int:
        return lines(git("show", f"{head}:{name}"))

    return len(wrong([head], length))
""",
        ("lines", "count"),
    ),
    "#163": (
        12,
        """\
import copy
import tempfile


def swaps(node: ast.AST) -> ast.AST:
    smaller = copy.copy(node)
    return smaller


def main(root: Path, base: str) -> list[str]:
    found: list[str] = []
    with tempfile.TemporaryDirectory() as LOCAL:
        found += survivors(copied(root, Path(LOCAL)), base)
    return found
""",
        ("copy", "folder"),
    ),
}
EVERY_BINDING = """\
import os.path
from json import loads
from pathlib import Path as Where


class Section: ...


async def write(out: list[str]) -> None:
    for Section in out:
        Where = out
    try:
        pass
    except OSError as loads:
        pass

    def read() -> bool:
        return bool(os := out)
"""
TODAYS_NEIGHBOURS = """\
from ritmelli.kernel.reaction import reactions


class Registry(NamedTuple):
    reactions: Mapping[tuple[str, type[Event]], Callable[..., Outcome[Any]]]


@pytest.fixture
def url() -> Iterator[str]:
    yield "http://127.0.0.1/setup.exe"


def run(url: str) -> list[str]:
    def create(name: str) -> str:
        return name

    return [create(url)]


def test_the_update_task(url: str) -> None:
    create = ("create", url)
"""


def flagged(source: str) -> list[tuple[int, str]]:
    return rule.check(Path("tools/planted.py"), ast.parse(source), source)


@pytest.mark.parametrize("pr", OCCURRENCES)
def test_it_flags_each_occurrence_and_not_the_call_next_to_it(pr: str) -> None:
    line, source, (local, _) = OCCURRENCES[pr]
    message = f"the local {local} hides the module's {local}. Rename the local."
    assert flagged(source.replace("LOCAL", local)) == [(line, message)]


@pytest.mark.parametrize("pr", OCCURRENCES)
def test_the_local_under_another_name_passes(pr: str) -> None:
    _, source, (_, renamed) = OCCURRENCES[pr]
    assert flagged(source.replace("LOCAL", renamed)) == []


def test_each_binding_of_a_local_and_each_name_the_module_binds_are_read() -> None:
    assert [line for line, _ in flagged(EVERY_BINDING)] == [10, 11, 14, 18]


def test_a_class_field_a_parameter_and_a_nested_def_of_today_pass() -> None:
    assert flagged(TODAYS_NEIGHBOURS) == []
