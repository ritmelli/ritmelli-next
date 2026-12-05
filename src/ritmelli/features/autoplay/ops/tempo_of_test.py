from dataclasses import replace

import pytest

from ritmelli.features.autoplay.ops.tempo_of import tempo_of
from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import LibraryState, Record, Tempo
from ritmelli.kernel import State

KEPT = Tempo(98.0, None)
MEASURED = Tempo(127.46, 128.2)
RECORD = Record("r1", "One", 200.0, "aaaaaaaaaaa", None, None, "", tempo=KEPT)
ANALYZED = AutoplayState(analyzed=(VideoTempo("youtube:aaaaaaaaaaa", MEASURED),))


@pytest.mark.parametrize(
    ("shelf", "ref", "tempo"),
    [
        ((RECORD,), "shelf:r1", KEPT),
        ((replace(RECORD, tempo=None),), "shelf:r1", MEASURED),
        ((), "youtube:aaaaaaaaaaa", MEASURED),
        ((), "youtube:bbbbbbbbbbb", None),
    ],
)
def test_the_tempo_of_the_record_else_the_one_measured_for_its_video(
    shelf: tuple[Record, ...], ref: str, tempo: Tempo | None
) -> None:
    state = State().put(LibraryState(shelf=shelf)).put(ANALYZED)
    assert tempo_of(state, ref) == tempo
