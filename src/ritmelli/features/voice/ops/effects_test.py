import pytest

from ritmelli.features.voice.ops.effects import effects

EFFECT = 'order = {}\ngroup = "radio"\ncompensation_db = 0\nname = {{pt = "Um", en = "One"}}\ndesc = {{pt = "Um", en = "One"}}\n'


def test_effects_reads_each_toml_of_the_folder_once_in_their_order(
    tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch
) -> None:
    voice = tmp_path_factory.mktemp("voice")
    (folder := voice / "effects").mkdir()
    written = {"a.toml": EFFECT.format(2), "b.toml": EFFECT.format(1)}
    for name, text in written.items():
        (folder / name).write_text(text, "utf-8")
    anchored = {"ritmelli.features.voice": voice}.get
    monkeypatch.setattr("ritmelli.features.voice.ops.effects.files", anchored)
    effects.cache_clear()
    first = effects()
    again = effects()
    effects.cache_clear()
    assert [each.id for each in first] == ["b", "a"]
    assert again is first
