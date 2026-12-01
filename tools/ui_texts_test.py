import runpy
from pathlib import Path

import pytest
from ui_test import NPM, TOOL, faked

DECK = "ui/src/pieces/deck"
FLAT = '"deck.hint" = "The shelf is empty. Use the search at the top of the screen."\n'


def written(root: Path, texts: str) -> None:
    (root / DECK).mkdir(parents=True)
    (root / DECK / "texts.toml").write_text(texts, "utf-8")


@pytest.mark.parametrize(
    ("texts", "lacking"),
    [
        ('["deck.next"]\nen = "Next"\n', ["deck.next lacks pt"]),
        (
            FLAT + '["deck.next"]\npt = "Próxima"\n',
            ["deck.hint lacks en", "deck.hint lacks pt", "deck.next lacks en"],
        ),
    ],
)
def test_a_text_without_a_language_fails_the_step_and_names_it(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    texts: str,
    lacking: list[str],
) -> None:
    written(tmp_path, texts)
    ran = faked(monkeypatch, NPM, "")
    code = runpy.run_path(str(TOOL))["main"](tmp_path)
    said = "".join(f"{DECK}/texts.toml: {each}\n" for each in lacking)
    assert (code, capsys.readouterr().out, ran) == (1, said, [])


def test_texts_with_both_languages_let_the_step_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    written(tmp_path, '["deck.next"]\nen = "Next"\npt = "Próxima"\n')
    faked(monkeypatch, NPM, "")
    assert runpy.run_path(str(TOOL))["main"](tmp_path) == 0


def test_a_folder_with_no_texts_lets_the_step_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "ui" / "src" / "pieces" / "bar").mkdir(parents=True)
    faked(monkeypatch, NPM, "")
    assert runpy.run_path(str(TOOL))["main"](tmp_path) == 0
