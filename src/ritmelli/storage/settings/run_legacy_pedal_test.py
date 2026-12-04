import json
from pathlib import Path

from ritmelli.features.mix.state import MixState
from ritmelli.features.voice.state import VoiceState
from ritmelli.kernel import State
from ritmelli.storage.settings import run

SLICES = (MixState, VoiceState)


def test_the_settings_file_wins_over_the_old_pedal_file_which_gives_the_pitch(
    tmp_path: Path,
) -> None:
    library = tmp_path / "Ritmelli" / "library"
    library.mkdir(parents=True)
    old = {"voz": "high", "falante_hz": 112.4}
    (library / "pedal_voz.json").write_text(json.dumps(old))
    new = {"version": 1, "values": {"voice.pedal_voice": "deep"}}
    (library / "settings.json").write_text(json.dumps(new))

    state, _ = run.opened(tmp_path / "Ritmelli", SLICES, State())

    voice = state[VoiceState]
    assert (voice.pedal_voice, voice.speaker_hz) == ("deep", 112.4)


def test_an_old_pedal_file_that_is_not_json_gives_its_note_and_the_old_choices_come(
    tmp_path: Path,
) -> None:
    library = tmp_path / "Ritmelli" / "library"
    library.mkdir(parents=True)
    (library / "config.json").write_text(json.dumps({"vol": 0.7}))
    (library / "pedal_voz.json").write_bytes(b'{"voz": "high"')

    state, notes = run.opened(tmp_path / "Ritmelli", SLICES, State())

    assert notes == (
        (
            "library/pedal_voz.json is unreadable (Expecting ',' delimiter: line 1"
            " column 15 (char 14)): the voice and the speaker pitch it holds do not"
            " come in this run, and it is kept as it is"
        ),
    )
    assert state[MixState].volume == 0.7
