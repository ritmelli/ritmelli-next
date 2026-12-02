import sys
from pathlib import Path

import pytest

from ritmelli.features.voice.ops.effects import effects
from ritmelli.transports import screen
from ritmelli.transports.screen import texts, ui_folder

QUEUE = {"en": "The queue is empty.", "pt": "A fila está vazia."}


def test_the_installed_exe_has_the_ui_in_its_internal_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(tmp_path / "ritmelli.exe"))
    assert ui_folder() == tmp_path / "_internal" / "ui"


def test_the_texts_of_a_language_are_the_contract_messages_and_each_texts_toml(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    deck = tmp_path / "src" / "pieces" / "deck"
    deck.mkdir(parents=True)
    written = '["deck.next"]\nen = "Next"\npt = "Próxima"\n'
    (deck / "texts.toml").write_text(written, "utf-8")
    contract = {"messages": {"queue.empty": QUEUE}}
    monkeypatch.setattr(screen, "effects", lambda: ())
    assert [texts(contract, tmp_path, lang) for lang in ("en", "pt")] == [
        {"queue.empty": "The queue is empty.", "deck.next": "Next"},
        {"queue.empty": "A fila está vazia.", "deck.next": "Próxima"},
    ]


def test_the_texts_of_a_language_name_each_voice_effect_from_its_toml(
    tmp_path: Path,
) -> None:
    worded = [texts({"messages": {}}, tmp_path, lang) for lang in ("en", "pt")]
    named = {f"effect.{each.id}.name" for each in effects()}
    assert [set(each) for each in worded] == [named, named]
    assert [each["effect.radio-policia.name"] for each in worded] == [
        "Police radio",
        "Rádio de polícia",
    ]
