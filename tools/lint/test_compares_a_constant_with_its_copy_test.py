import ast
from pathlib import Path

import pytest
import test_compares_a_constant_with_its_copy as rule

OCCURRENCES = {
    "#224": (
        "src/ritmelli/kernel/effect_test.py",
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
    "#266": (
        "src/ritmelli/features/library/search_test.py",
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
        28,
        """\
def test_a_skip_waits_20_s_for_its_stream() -> None:
    assert Skip.TIMEOUT == 20.0
""",
        [29],
    ),
    "#379": (
        "src/ritmelli/features/queue/play_queued_test.py",
        33,
        """\
def test_the_reply_waits_through_the_tries_of_a_resolve_as_a_skip_does() -> None:
    assert PlayQueued.TIMEOUT == Skip.TIMEOUT
""",
        [34],
    ),
}
BARE = """\
def test_a_command_has_roles(kind) -> None:
    assert kind.ROLES
"""
GOOD = """\
def test_a_feature_module_that_declares_nothing_is_refused() -> None:
    assert str(refused.value) == NOTHING
"""
SPELLED = """\
def test_each_spelling() -> None:
    assert 20.0 == skip.Skip.TIMEOUT
    assert kept.KEPT == -64
    assert skip.NAMES == {"one": 1, "two": [2, skip.Role.PC]}
    assert REGISTRY.commands["search"].TIMEOUT == 30.0
"""


def flagged(where: str, source: str) -> list[int]:
    found = rule.check(Path(where), ast.parse(source), source)
    return [line for line, _ in found]


@pytest.mark.parametrize("pr", OCCURRENCES)
def test_it_flags_each_occurrence(pr: str) -> None:
    where, line, body, lines = OCCURRENCES[pr]
    padding = "\n" * (line - 1)
    assert flagged(where, padding + body) == lines


def test_a_bare_assert_a_value_the_code_made_and_a_file_not_a_test_pass() -> None:
    where, _, body, _ = OCCURRENCES["#261"]
    assert flagged("src/ritmelli/kernel/command_test.py", BARE + GOOD) == []
    assert flagged(where.replace("_test", ""), body) == []


def test_a_flipped_negative_nested_or_registry_copy_is_flagged() -> None:
    assert flagged("tools/a_measure.py", SPELLED) == [2, 3, 4, 5]
