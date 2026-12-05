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
    "#632": (
        """\
def request(target: str) -> Mapping[str, Any]:
    window = {"shortest": effect.shortest, "longest": effect.longest}
    return {"op": "similar", "target": target, "count": effect.count} | window
""",
        [3],
    ),
}
ANOTHER_TYPE = """\
items = [1]
items += (2,)
asked = json.dumps({"speaker_hz": None} | {k: str(v) for k, v in paths.items()})
window = {"shortest": 60.0, "longest": 600.0}
sent = {k: str(v) for k, v in effect.items()} | window
"""
USED_AGAIN_OR_ELSEWHERE = """\
volumes = ('{"step": "sideways"}',)
print(volumes)
volumes += ('{"level": "x"}',)
window = {"shortest": 60.0, "longest": 600.0}
sent = {"op": "similar"} | window
print(window)
MOUSE = {"button": "left", "clickCount": 1}


def hand(phase: int, x: float, y: float) -> tuple[str, Mapping[str, object]]:
    mouse = {"type": PRESS[phase], "x": x, "y": y} | MOUSE
    return "Input.dispatchMouseEvent", mouse
"""
DICT_ANNOTATED_OR_IN_A_BLOCK = """\
def f() -> None:
    volumes: tuple[str, ...] = ('{"step": "sideways"}',)
    items = []
    volumes += ('{"level": "x"}',)
try:
    pass
finally:
    items = [1]
    items += [2]
one: dict[str, Json] = {"id": "fixture0001", "hash": "1" * 64, "nome": "One"}
one |= {"desde": "2026-01-02T03:04:05", "visto": "2026-01-03T04:05:06"}
devices = [{"name": name} | {"max_input_channels": ins} for name, ins in devices]
said = {"key": "a"}
keyed = [
    {"type": kind} | said for kind in ("keyDown", "keyUp")
]
"""


def flagged(source: str) -> list[int]:
    found = rule.check(Path("src/a.py"), ast.parse(source), source)
    return sorted(line for line, _ in found)


@pytest.mark.parametrize("pr", OCCURRENCES)
def test_it_flags_each_occurrence(pr: str) -> None:
    source, lines = OCCURRENCES[pr]
    assert flagged(source) == lines


def test_a_tuple_joined_to_a_list_or_a_dict_to_a_comprehension_passes() -> None:
    assert flagged(ANOTHER_TYPE) == []


def test_a_name_used_again_or_bound_in_another_block_passes() -> None:
    assert flagged(USED_AGAIN_OR_ELSEWHERE) == []


def test_a_dict_an_annotated_binding_or_a_join_in_any_block_is_flagged() -> None:
    assert flagged(DICT_ANNOTATED_OR_IN_A_BLOCK) == [4, 9, 11, 12, 15]
