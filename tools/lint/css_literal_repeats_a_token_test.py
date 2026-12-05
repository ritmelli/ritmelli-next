import ast
from pathlib import Path

import css_literal_repeats_a_token as rule
import pytest

REPO = Path(__file__).parents[2]
DECK = r"""#deck:has(> canvas[data-drawn]) .save .ring { background: conic-gradient(var(--amber) var(--p), rgba(42, 24, 18, .25) 0); }
"""
SHELF = r"""  background: radial-gradient(circle at 35% 35%, #FFD1C6, var(--signal) 55%, #9B2F20); box-shadow: 0 0 10px 2px rgba(242, 115, 94, .5);
}
#shelf .download .error { font-size: .8125rem; line-height: 1.3; overflow-wrap: anywhere; }
#shelf .retry {
  justify-self: start; min-height: 2rem; padding: 0; border: 0; background: none; font-size: .8125rem;
  text-decoration: underline; text-decoration-color: rgba(238, 227, 207, .4); text-underline-offset: 3px;
"""
OCCURRENCES = {
    "#1060": ("ui/src/pieces/deck/piece.css", 52, DECK, [52]),
    "#1070": ("ui/src/pieces/shelf/piece.css", 78, SHELF, [78, 83]),
}
FIXED = r"""#deck:has(> canvas[data-drawn]) .save .ring { background: conic-gradient(var(--amber) var(--p), color-mix(in srgb, var(--ink) 25%, transparent) 0); }
  background: radial-gradient(circle at 35% 35%, #FFD1C6, var(--signal) 55%, #9B2F20); box-shadow: 0 0 10px 2px color-mix(in srgb, var(--signal) 50%, transparent);
#bar .mute[aria-pressed="true"] { color: #8E1E14; background: color-mix(in srgb, var(--signal) 22%, transparent); }
#usage::backdrop { background: rgb(20 10 6 / .62); }
"""
FORMS = r"""#bar .sub { color: #5c4a3c; }
#queue dialog::backdrop { background: rgb(23 17 15 / 60%); }
  background: rgba(255,240,220,.04); border: 1px solid rgba(238,227,207,.28); font-weight: 500;
:root { --shade: rgba(23, 17, 15, .72); }
"""
WANTED = [
    (1, "#5c4a3c repeats var(--ink-2)"),
    (2, "rgb(23 17 15 / 60%) repeats var(--vinyl)"),
    (3, "rgba(238,227,207,.28) repeats var(--ivory)"),
    (4, "rgba(23, 17, 15, .72) repeats var(--vinyl)"),
]
BASE = """:root {
  color-scheme: dark;
  --ink: #2a1812;
  --ink-2: #5C4A3C;
}
#notice .lamp { box-shadow: 0 0 0 2px #1A0B04; --shade: #2A1812; }
"""


def flagged(path: str, first: int, css: str) -> list[tuple[int, str]]:
    return rule.check(Path(path), ast.parse(""), "\n" * (first - 1) + css)


@pytest.mark.parametrize("pr", OCCURRENCES)
def test_it_flags_each_occurrence(pr: str) -> None:
    path, first, css, lines = OCCURRENCES[pr]
    assert [line for line, _ in flagged(path, first, css)] == lines


def test_the_message_names_each_token_of_the_color() -> None:
    message = (
        "rgba(42, 24, 18, .25) repeats var(--rosewood) or var(--ink)"
        " of ui/src/base.css. Write the var(), and for an alpha of N%,"
        " color-mix(in srgb, var(--name) N%, transparent)."
    )
    assert flagged(*OCCURRENCES["#1060"][:3]) == [(52, message)]


def test_the_var_and_a_color_of_no_token_pass() -> None:
    assert flagged("ui/src/pieces/deck/piece.css", 1, FIXED) == []


def test_a_token_color_in_any_form_is_flagged() -> None:
    found = flagged("ui/src/pieces/bar/piece.css", 1, FORMS)
    assert [(line, text.partition(" of ")[0]) for line, text in found] == WANTED


def test_only_the_root_of_base_css_holds_the_tokens() -> None:
    assert REPO / rule.BASE in REPO.glob(rule.FILES)
    assert rule.tokens(BASE) == {0x2A1812: ["--ink"], 0x5C4A3C: ["--ink-2"]}
    assert [line for line, _ in flagged(rule.BASE.as_posix(), 1, BASE)] == [6]
