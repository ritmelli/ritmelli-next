import ast
from pathlib import Path

import pytest
import text_key_not_snake_case as rule

ROOT = Path(__file__).resolve().parents[2]
OCCURRENCES = {
    "#782": ("ui/src/pieces/shutdown/texts.toml", 25, "shutdown.offText"),
    "#788": ("ui/src/pieces/welcome/texts.toml", 45, "devices.discordHint"),
    "#792": ("ui/src/pieces/search/texts.toml", 5, "search.promptShort"),
}
NEIGHBOURS = """\
["search.prompt"]
["offline.off_text"]
["devices.same_mic"]
"""


def flagged(path: str, source: str) -> list[int]:
    assert ROOT / path in ROOT.glob(rule.FILES)
    found = rule.check(Path(path), ast.parse(""), source)
    return [line for line, _ in found]


@pytest.mark.parametrize("pr", OCCURRENCES)
def test_it_flags_each_occurrence(pr: str) -> None:
    path, line, key = OCCURRENCES[pr]
    assert flagged(path, "\n" * (line - 1) + f'["{key}"]\n') == [line]


def test_snake_case_neighbours_pass() -> None:
    assert flagged("ui/src/pieces/offline/texts.toml", NEIGHBOURS) == []
