import ast
from pathlib import Path
from unittest import mock

import constant_with_no_reader as rule
import pytest

ENGINE = "ui/src/pixel/engine.js"
LETTERS = "ui/src/pixel/letters.js"
DIM = (
    "export const dim = (color, k) =>\n"
    "  rgb((color & 255) * k | 0, ((color >> 8) & 255) * k | 0,"
    " ((color >> 16) & 255) * k | 0, color >>> 24);\n"
)
LETTERS_HEAD = (
    "/**\n"
    " * The bitmap letters of the plates of the desk.\n"
    " * BOLD writes the titles: capitals 9 cells high, an x 7.\n"
    " * REGULAR writes the counts: digits 7 cells high, an x 5.\n"
    " */\n"
)
REGULAR = 'export const REGULAR = {\n  "0": [".###.", "##.##", ".###."],\n};\n'
OCCURRENCES = {
    "#774 dim": (ENGINE, "\n" * 32 + DIM, f"dim at {ENGINE}:33"),
    "#774 REGULAR": (
        LETTERS,
        LETTERS_HEAD + "\n" * 37 + REGULAR,
        f"REGULAR at {LETTERS}:43",
    ),
}
RGB = "export const rgb = (r, g, b, a = 255) => ((a << 24) | (b << 16) | (g << 8) | r) >>> 0;\n"
DECK = (
    "import { CELL, CREAM, INK, OUTLINE, OUTLINE_SOFT, PLATE, SHADOW, SHADOW_SOFT, WOOD,"
    ' dot, paint, rgb } from "../engine.js";\n'
    "const ACCENTS = {\n"
    '  "á": "a\\u0301",\n'
    '  "Á": "A\\u0301",\n'
    "};\n"
)
BAR = "ui/src/pieces/bar/piece.js"
FORMS = {
    "const": (
        (ENGINE, "\n" * 26 + RGB + "\nexport const OUTLINE = rgb(26, 11, 4);\n"),
        ("ui/src/pixel/sheets/deck.js", DECK),
        f"OUTLINE at {ENGINE}:29",
    ),
    "function": (
        (BAR, "\n" * 47 + "export function mount(root, { send, mirror, t }) {\n}\n"),
        (
            "ui/src/layouts/phone.js",
            'import { mount as bar } from "../pieces/bar/piece.js";\n',
        ),
        f"mount at {BAR}:48",
    ),
    "async function": (
        ("ui/src/send.js", "\n" * 12 + "export async function send(name, args) {\n}\n"),
        ("ui/src/main.js", 'import { send } from "./send.js";\n'),
        "send at ui/src/send.js:13",
    ),
}


def exports(root: Path, files: dict[str, str]) -> list[str]:
    for where, text in files.items():
        (root / where).parent.mkdir(parents=True, exist_ok=True)
        (root / where).write_text(text, "utf-8")
    return rule.unread_exports(root)


@pytest.mark.parametrize("found", OCCURRENCES)
def test_it_flags_each_occurrence(found: str, tmp_path: Path) -> None:
    where, text, hit = OCCURRENCES[found]
    assert exports(tmp_path, {where: text}) == [hit]


@pytest.mark.parametrize("form", FORMS)
def test_an_export_passes_with_its_reader_of_today_and_is_flagged_without(
    form: str, tmp_path: Path
) -> None:
    (where, text), (reader, read), hit = FORMS[form]
    assert exports(tmp_path / "alone", {where: text}) == [hit]
    assert exports(tmp_path / "read", {where: text, reader: read}) == []


def test_it_reports_on_its_own_file(tmp_path: Path) -> None:
    where, text, _ = OCCURRENCES["#774 dim"]
    exports(tmp_path, {where: text})
    empty = ast.parse("")
    message = (
        "no code in the repo reads dim at ui/src/pixel/engine.js:33."
        " Delete it, or add it with its reader."
    )
    with mock.patch.object(rule, "ROOT", tmp_path):
        assert rule.check(Path("tools/lint/constant_with_no_reader.py"), empty, "") == [
            (1, message)
        ]
        assert rule.check(Path("tools/lint/run.py"), empty, "") == []
