import runpy
from pathlib import Path

import pytest
from ui_test import NPM, TOOL, faked

DECK = "ui/src/pieces/deck"


def written(root: Path, texts: str) -> None:
    (root / DECK).mkdir(parents=True)
    (root / DECK / "texts.toml").write_text(texts, "utf-8")


@pytest.mark.parametrize(("given", "lacking"), [("en", "pt"), ("pt", "en")])
def test_a_text_without_one_language_fails_the_step_and_names_it(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    given: str,
    lacking: str,
) -> None:
    written(tmp_path, f'["deck.next"]\n{given} = "Next"\n')
    ran = faked(monkeypatch, NPM, "")
    code = runpy.run_path(str(TOOL))["main"](tmp_path)
    said = f"{DECK}/texts.toml: deck.next lacks {lacking}\n"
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
