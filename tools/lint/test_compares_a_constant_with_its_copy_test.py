import ast
from pathlib import Path

import pytest
import test_compares_a_constant_with_its_copy as rule

OCCURRENCES = {
    "#224": (
        "src/ritmelli/kernel/effect_test.py",
        "from ritmelli.kernel.effect import EFFECT_PACKAGES, Executor, executors\n",
        119,
        """\
def test_the_app_looks_for_executors_in_the_four_effect_packages() -> None:
    assert EFFECT_PACKAGES == (
        "ritmelli.audio",
        "ritmelli.storage",
        "ritmelli.sources",
        "ritmelli.ports",
    )
""",
        [120],
    ),
    "#227": (
        "src/ritmelli/kernel/command_test.py",
        "from ritmelli.kernel import Command, Role\n",
        94,
        """\
def test_the_commands_and_slices_of_a_package_are_found_by_folder() -> None:
    assert Command.TIMEOUT == 10.0
""",
        [95],
    ),
    "#266": (
        "src/ritmelli/features/library/search_test.py",
        "from ritmelli.features.library.search import Search\n",
        21,
        """\
def test_the_pc_and_the_phone_search_and_wait_up_to_30_s() -> None:
    assert Search.ROLES == {Role.PC, Role.PHONE}
    assert Search.TIMEOUT == 30.0
""",
        [22, 23],
    ),
    "#261": (
        "src/ritmelli/features/queue/skip_test.py",
        "from ritmelli.features.queue.skip import Skip\n",
        28,
        """\
def test_a_skip_waits_20_s_for_its_stream() -> None:
    assert Skip.TIMEOUT == 20.0
""",
        [29],
    ),
}
PLANTED = """\
from ritmelli.kernel import Role


def test_the_commands_of_a_planted_package(registry, kind) -> None:
    play = registry.commands["play_queued"]
    assert play.ROLES == {Role.PC, Role.REMOTE}
    assert registry.commands["skip"].ROLES == {Role.PC}
    assert kind.ROLES
"""
SPELLED = """\
import ritmelli.kernel.effect
from ritmelli.features.queue import skip
from ritmelli.kernel import reply as kept


def test_each_spelling() -> None:
    assert 20.0 == skip.Skip.TIMEOUT
    assert kept.KEPT == -64
    assert skip.NAMES == {"one": 1, "two": [2, skip.Role.PC]}
    assert ritmelli.kernel.effect.EFFECT_PACKAGES == ()
"""


def flagged(where: str, source: str) -> list[int]:
    found = rule.check(Path(where), ast.parse(source), source)
    return [line for line, _ in found]


@pytest.mark.parametrize("pr", OCCURRENCES)
def test_it_flags_each_occurrence(pr: str) -> None:
    where, imports, line, body, lines = OCCURRENCES[pr]
    padding = "\n" * (line - 1 - imports.count("\n"))
    assert flagged(where, imports + padding + body) == lines


def test_what_the_test_built_and_a_file_that_is_not_a_test_pass() -> None:
    where, imports, _, body, _ = OCCURRENCES["#261"]
    assert flagged("src/ritmelli/kernel/command_test.py", PLANTED) == []
    assert flagged(where.replace("_test", ""), imports + body) == []


def test_a_flipped_negative_nested_or_dotted_copy_is_flagged() -> None:
    assert flagged("tools/a_test.py", SPELLED) == [7, 8, 9, 10]
