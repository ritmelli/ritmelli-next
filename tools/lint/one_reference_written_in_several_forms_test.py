import ast
from pathlib import Path

import one_reference_written_in_several_forms as rule
import pytest

CLEAR = '''"""Clear: the queue and the built order of shuffle empty. The similar entries of autoplay
that were in it do not come back in this session. In v0.7.0: server.py:1402-1406.
"""
'''
PAUSE = '''"""Pause the deck and silence the quick sounds on top of it, and the shelf keeps where
the record stopped. As `server.py:2169-2172` of v0.7.0."""
'''
DELETE = '''"""Delete a record from the shelf, and its file. The deck keeps playing it, and the file
goes when the deck lets go of it, unless the record is saved again first. The record
leaves the queue and the history too.
As the DELETE /api/library/{iid} of v0.7.0, server.py:2090-2099."""
'''
CASES = {
    "#339": (
        "src/ritmelli/features/queue/clear.py",
        CLEAR,
        2,
        ("In v0.7.0: server.py:1402-1406.", "As `server.py:1402-1406` of `v0.7.0`."),
    ),
    "#341": (
        "src/ritmelli/features/playback/pause.py",
        PAUSE,
        2,
        ("v0.7.0.", "`v0.7.0`."),
    ),
    "#347": (
        "src/ritmelli/features/library/delete.py",
        DELETE,
        4,
        ("of v0.7.0, server.py:2090-2099", "in `server.py:2090-2099` of `v0.7.0`"),
    ),
}


def flagged(path: str, source: str) -> list[int]:
    return [line for line, _ in rule.check(Path(path), ast.parse(source), source)]


@pytest.mark.parametrize("pr", CASES)
def test_it_flags_each_occurrence_and_passes_it_in_the_form(pr: str) -> None:
    path, source, line, (other, form) = CASES[pr]
    assert flagged(path, source) == [line]
    assert flagged(path, source.replace(other, form)) == []


def test_it_flags_each_line_with_a_citation_out_of_the_form() -> None:
    source = '"""As `server.py:1` of `v0.7.0` and\n`engine.py:2` of\n`v0.7.0`, server.py:3 and engine.py:4."""\n'
    assert flagged("src/ritmelli/features/a.py", source) == [2, 3]


def test_outside_a_module_docstring_of_features_it_passes() -> None:
    assert flagged("src/ritmelli/audio/clear.py", CLEAR) == []
    why = 'HISTORY = Constant(50, "tracks", why="In v0.7.0: server.py:1188.")\n'
    assert flagged("src/ritmelli/features/queue/ops/retire.py", why) == []
    assert flagged("src/ritmelli/features/a.py", '"""See server.py:1402."""\n') == []
