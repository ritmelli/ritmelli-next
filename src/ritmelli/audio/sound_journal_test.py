import json
import time
from dataclasses import asdict
from pathlib import Path

import pytest

from ritmelli.audio import messages
from ritmelli.audio.a_to_b_test import Told, next_track
from ritmelli.audio.device import Memory
from ritmelli.audio.feeder import Feed
from ritmelli.audio.feeder_test import Tape, music, opener
from ritmelli.audio.lap_test import no_dll
from ritmelli.audio.ring_test import text as text
from ritmelli.audio.sound import Sound
from ritmelli.audio.sound_test import Realtime, drawer, reading
from ritmelli.audio.transition.planner import Planned


def planned(text: str, journal: Path, plans: int) -> Told:
    told = Told()
    tapes = opener(*(Tape(music(*[0.25] * n), None) for n in (400, *[100] * plans)))
    ring = reading(text, messages.BLOCK)[0]
    sound = Sound(ring, no_dll, tapes, drawer(), 12000, Realtime(), told, None, journal)
    sound.use(Memory(), 0)
    sound.start()
    try:
        sound.feed(0, Feed(1, "a.webm", 60.0, False, False))
        sound.send(messages.Load(1, 0, 1, 60.0))
        sound.send(messages.Hold(2, 0))
        told.wait(messages.Held)
        for each in range(plans):
            sound.prepare(next_track(2 + each, "b.webm"), (None, None), told)
            told.wait(Planned, each + 1)
    finally:
        sound.stop()
    return told


def test_after_a_plan_its_line_reaches_the_file_of_the_day(
    text: str, tmp_path: Path
) -> None:
    journal, began = tmp_path / "logs" / "passagens", time.time()
    told = planned(text, journal, 1)
    [held], [answer] = told.of(messages.Held), told.of(Planned)
    [day] = journal.iterdir()
    said = json.loads(day.read_text("utf-8"))
    assert began <= said.pop("time") <= time.time() and 0 < said.pop("took") < 1
    assert said == {
        "plan": asdict(answer.plan),
        "file_end": 64.0,
        "portrait": [-12.0] * 40,
        "ahead": answer.plan.at - held.seconds,
        "volume_at": pytest.approx(63.75),
        "volume_ahead": pytest.approx(63.75 - held.seconds),
    }


def test_a_journal_that_cannot_be_written_says_so_once_and_the_plans_go_on(
    text: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    taken = tmp_path / "passagens-ç"
    taken.write_text("", "utf-8")
    assert len(planned(text, taken, 2).of(Planned)) == 2
    said = capsys.readouterr().err
    assert said.startswith("the journal of transitions failed: ")
    assert said.count("\n") == 1 and said.endswith("passagens-\\xe7'\"\n")
