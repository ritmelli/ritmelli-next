import ast
from pathlib import Path

import collection_literal_concatenation as rule
import pytest

OCCURRENCES = {
    "#42": (
        """\
for n, (old, saved, only_service, pc.slow) in enumerate(
    ((b"0.900.1", OTHER, True, ""), (b"0.7.0", DIGEST, False, ""))
    + ((b"0.7.0", DIGEST, False, BUILDER),)
):
    pc.calls.clear()
""",
        [2],
    ),
    "#243": (
        """\
volumes = ('{"step": "sideways"}', '{"level": "x"}', '{"level": true}')
volumes += ('{"level": NaN}', '{"level": Infinity}', '{"extra": 1}')
shelves = ('{"count": true}', '{"count": 5.0}', '{"tracks": [{"title": "One"}]}')
shelves += ('{"tracks": [{"title": "One", "path": "p", "size": 1}]}',)
got = [decode(Volume, json.loads(each)) for each in volumes]
got += [decode(ShelfState, json.loads(each)) for each in shelves]
""",
        [2, 4],
    ),
}
ANOTHER_TYPE = """\
items = [1]
items += (2,)
"""
USED_BETWEEN = """\
volumes = ('{"step": "sideways"}',)
print(volumes)
volumes += ('{"level": "x"}',)
"""
ANNOTATED_OR_IN_A_BLOCK = """\
def f() -> None:
    volumes: tuple[str, ...] = ('{"step": "sideways"}',)
    items = []
    volumes += ('{"level": "x"}',)
try:
    pass
finally:
    items = [1]
    items += [2]
"""


def flagged(source: str) -> list[int]:
    found = rule.check(Path("src/a.py"), ast.parse(source), source)
    return [line for line, _ in found]


@pytest.mark.parametrize("pr", OCCURRENCES)
def test_it_flags_each_occurrence(pr: str) -> None:
    source, lines = OCCURRENCES[pr]
    assert flagged(source) == lines


def test_a_tuple_joined_to_a_list_passes() -> None:
    assert flagged(ANOTHER_TYPE) == []


def test_a_use_of_the_name_between_the_two_passes() -> None:
    assert flagged(USED_BETWEEN) == []


def test_an_annotated_binding_or_a_join_in_any_block_is_flagged() -> None:
    assert flagged(ANNOTATED_OR_IN_A_BLOCK) == [4, 9]
