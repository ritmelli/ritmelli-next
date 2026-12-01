import sys
from pathlib import Path

import pytest

from ritmelli.transports.screen import texts, ui_folder

QUEUE = {"en": "The queue is empty.", "pt": "A fila está vazia."}


def test_from_the_source_the_ui_is_the_folder_of_the_repo() -> None:
    assert (ui_folder() / "index.html").is_file()


def test_the_installed_exe_has_the_ui_in_its_internal_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(tmp_path / "ritmelli.exe"))
    assert ui_folder() == tmp_path / "_internal" / "ui"


def test_the_texts_of_a_language_are_the_contract_messages_and_each_texts_toml(
    tmp_path: Path,
) -> None:
    deck = tmp_path / "src" / "pieces" / "deck"
    deck.mkdir(parents=True)
    written = '["deck.next"]\nen = "Next"\npt = "Próxima"\n'
    (deck / "texts.toml").write_text(written, "utf-8")
    contract = {"messages": {"queue.empty": QUEUE}}
    assert [texts(contract, tmp_path, lang) for lang in ("en", "pt")] == [
        {"queue.empty": "The queue is empty.", "deck.next": "Next"},
        {"queue.empty": "A fila está vazia.", "deck.next": "Próxima"},
    ]
