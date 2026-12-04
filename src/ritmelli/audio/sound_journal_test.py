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

pytestmark = pytest.mark.filterwarnings(
    "error::pytest.PytestUnhandledThreadExceptionWarning"
)


def test_after_a_plan_its_line_reaches_the_file_of_the_day(
    text: str, tmp_path: Path
) -> None:
    told, journal, began = Told(), tmp_path / "logs" / "passagens", time.time()
    a, b = Tape(music(*[0.25] * 400), None), Tape(music(*[0.25] * 100), None)
    ring = reading(text, messages.BLOCK)[0]
    tapes = opener(a, b)
    sound = Sound(ring, no_dll, tapes, drawer(), 12000, Realtime(), told, None, journal)
    sound.use(Memory(), 0)
    sound.start()
    try:
        sound.feed(0, Feed(1, "a.webm", 60.0, False, False))
        sound.send(messages.Load(1, 0, 1, 60.0))
        sound.send(messages.Hold(2, 0))
        [held] = told.wait(messages.Held)
        sound.prepare(next_track(2, "b.webm"), (None, None), told)
        [planned] = told.wait(Planned)
    finally:
        sound.stop()
    [day] = journal.iterdir()
    said = json.loads(day.read_text("utf-8"))
    assert began <= said.pop("time") <= time.time() and 0 < said.pop("took") < 1
    assert said == {
        "plan": asdict(planned.plan),
        "end": 64.0,
        "portrait": [-12.0] * 40,
        "ahead": planned.plan.at - held.seconds,
    }
