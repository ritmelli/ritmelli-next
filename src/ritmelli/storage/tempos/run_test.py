import json
from dataclasses import replace
from pathlib import Path

import pytest

from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import LibraryState, Record, Tempo
from ritmelli.kernel import Event, State
from ritmelli.storage.album_tracks.run_test import BAD_JSON, written
from ritmelli.storage.effects import SaveTempos
from ritmelli.storage.tempos import run

OLD = (
    '{"fixture0010": {"ini": 120.47, "fim": null},'
    ' "fixture0012": {"ini": null, "fim": 95.96}}'
)


def record(video: str, tempo: Tempo | None, /) -> Record:
    return Record(video, video, 200.0, video, None, None, "2026-12-01", tempo=tempo)


def test_the_old_and_the_new_file_open_together_and_a_record_takes_its_video_tempo(
    tmp_path: Path,
) -> None:
    rows = [{"ref": "youtube:fixture0012", "tempo": {"start": 96.0, "end": 96.5}}]
    new = json.dumps({"version": 1, "analyzed": rows})
    written(tmp_path, {"andamentos.json": OLD, "tempos.json": new})
    own, other = record("fixture0010", Tempo(90.0, 91.0)), record("fixture0017", None)
    fed = replace(record("fixture0012", None), lufs=-14.0)
    shelf = (own, fed, other)
    state, notes = run.opened(tmp_path, State().put(LibraryState(shelf=shelf)))
    found = (
        VideoTempo("youtube:fixture0010", Tempo(120.47, None)),
        VideoTempo("youtube:fixture0012", Tempo(96.0, 96.5)),
    )
    measured = (own, replace(fed, tempo=Tempo(96.0, 96.5)), other)
    opened = (state[AutoplayState].analyzed, state[LibraryState].shelf, notes)
    assert opened == (found, measured, ())

    later = (*found, VideoTempo("youtube:fixture0016", Tempo(None, None)))
    run.save_tempos(SaveTempos(later), list[Event]().append)
    again, _ = run.opened(tmp_path, State())
    assert again[AutoplayState].analyzed == later


def test_tempo_files_that_do_not_open_give_notes_and_block_every_save_of_tempos(
    tmp_path: Path,
) -> None:
    written(tmp_path, {"andamentos.json": "[]", "tempos.json": "{"})
    state, notes = run.opened(tmp_path, State())
    old = (
        "library/andamentos.json does not open (it is not a JSON object): none of"
        " its tempos come in this run, and it is kept as it is"
    )
    blocked = (
        f"library/tempos.json does not open ({BAD_JSON}): none of its tempos come"
        " in this run, it is kept as it is, and none is saved"
    )
    assert (state[AutoplayState], notes) == (AutoplayState(), (old, blocked))
    with pytest.raises(RuntimeError) as refused:
        run.save_tempos(SaveTempos(()), list[Event]().append)
    assert str(refused.value) == blocked
