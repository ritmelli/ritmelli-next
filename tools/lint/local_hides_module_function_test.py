import ast
from pathlib import Path

import local_hides_module_function as rule
import pytest

OCCURRENCES = {
    "#158": (
        2,
        """\
def wrong(files: list[str], length: Callable[[str], int]) -> list[str]:
    lines = max(map(length, files), default=0)
    return [f"the file has {lines} lines"]


def lines(data: bytes) -> int:
    return len(data.splitlines())


def main(head: str) -> int:
    def length(name: str) -> int:
        return lines(git("show", f"{head}:{name}"))

    return len(wrong([head], length))
""",
        "lines",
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
    with tempfile.TemporaryDirectory() as copy:
        found += survivors(copied(root, Path(copy)), base)
    return found
""",
        "copy",
    ),
}
EVERY_BINDING = """\
import os.path
from pathlib import Path as Where

if sys.platform == "win32":
    import winreg


class Section: ...


async def write(out: list[str]) -> None:
    for Section in out:
        Where = out
    try:
        pass
    except OSError as winreg:
        pass

    def read() -> bool:
        return bool(os := out)
"""
GOOD_FORMS = """\
from ritmelli.kernel.reaction import reactions


def url() -> str: ...


def run(url: str) -> list[str]:
    def create(name: str) -> str:
        return name


def test_the_update_task() -> None:
    create = "create"

    class Registry(NamedTuple):
        reactions: Mapping[tuple[str, type[Event]], Callable[..., Outcome[Any]]]
"""


def flagged(source: str) -> list[tuple[int, str]]:
    return rule.check(Path("tools/planted.py"), ast.parse(source), source)


@pytest.mark.parametrize("pr", OCCURRENCES)
def test_it_flags_each_occurrence_and_not_the_call_next_to_it(pr: str) -> None:
    line, source, local = OCCURRENCES[pr]
    message = f"the local {local} hides the module's {local}. Rename the local."
    assert flagged(source) == [(line, message)]


def test_each_binding_of_a_local_and_each_name_the_module_binds_are_read() -> None:
    assert [line for line, _ in flagged(EVERY_BINDING)] == [12, 13, 16, 20]


def test_a_class_field_a_parameter_and_a_nested_def_pass() -> None:
    assert flagged(GOOD_FORMS) == []
