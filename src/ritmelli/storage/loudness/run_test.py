import json
from pathlib import Path

import pytest

from ritmelli.features.library.state import LibraryState, VideoLoudness
from ritmelli.kernel import Event, State
from ritmelli.storage.album_tracks.run_test import BAD_JSON, written
from ritmelli.storage.effects import SaveLoudness
from ritmelli.storage.loudness import run

OLD = '{"fixture0010": -7.9, "fixture0012": -11.2, "fixture0013": "loud"}'
OPENED = (
    VideoLoudness("youtube:fixture0010", -7.9),
    VideoLoudness("youtube:fixture0012", -11.2),
)


def test_the_old_and_the_new_file_open_together_and_a_save_writes_the_new_one(
    tmp_path: Path,
) -> None:
    rows = [{"ref": "youtube:fixture0012", "lufs": -10.5}]
    new = json.dumps({"version": 1, "loudness": rows})
    written(tmp_path, {"sonoridades.json": OLD, "loudness.json": new})
    state, notes = run.opened(tmp_path, State())
    found = (OPENED[0], VideoLoudness("youtube:fixture0012", -10.5))
    assert (state[LibraryState].loudness, notes) == (found, ())

    later = (*found, VideoLoudness("youtube:fixture0016", -6.3))
    run.save_loudness(SaveLoudness(later), list[Event]().append)
    again, _ = run.opened(tmp_path, State())
    old = (tmp_path / "library" / "sonoridades.json").read_text(encoding="utf-8")
    assert (again[LibraryState].loudness, old) == (later, OLD)


@pytest.mark.parametrize(
    ("text", "reason"),
    [
        ("{", BAD_JSON),
        (
            '{"version": 1, "loudness": [{"ref": "youtube:fixture0012"}]}',
            "The argument loudness.lufs is missing.",
        ),
    ],
)
def test_a_new_file_that_does_not_open_blocks_every_save_over_it(
    text: str, reason: str, tmp_path: Path
) -> None:
    written(tmp_path, {"sonoridades.json": OLD, "loudness.json": text})
    state, notes = run.opened(tmp_path, State())
    blocked = (
        f"library/loudness.json does not open ({reason}): none of its loudness"
        " measures come in this run, it is kept as it is, and none is saved"
    )
    assert (state[LibraryState].loudness, notes) == (OPENED, (blocked,))
    with pytest.raises(RuntimeError) as refused:
        run.save_loudness(SaveLoudness(OPENED), list[Event]().append)
    new = (tmp_path / "library" / "loudness.json").read_text(encoding="utf-8")
    assert (str(refused.value), new) == (blocked, text)


def test_an_old_file_that_does_not_open_gives_a_note_and_no_measure(
    tmp_path: Path,
) -> None:
    written(tmp_path, {"sonoridades.json": "[]"})
    state, notes = run.opened(tmp_path, State())
    note = (
        "library/sonoridades.json does not open (it is not a JSON object): none of"
        " its loudness measures come in this run, and it is kept as it is"
    )
    assert (state[LibraryState], notes) == (LibraryState(), (note,))
