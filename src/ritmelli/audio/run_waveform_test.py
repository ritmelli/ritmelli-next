import threading
import time
from base64 import b64encode
from collections.abc import Callable
from queue import SimpleQueue

import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio import run
from ritmelli.audio.effects import (
    DrawWaveform,
    FileReleased,
    WaveformDrawn,
    WaveformFailed,
)
from ritmelli.audio.feeder import Decoder, Feed, OpenDecoder
from ritmelli.audio.feeder_test import Frozen, Tape, music, opener
from ritmelli.audio.lap_test import no_dll
from ritmelli.audio.messages import CHANNELS, RATE, Load
from ritmelli.audio.sound import Sound
from ritmelli.audio.sound_test import Realtime, drawer
from ritmelli.audio.waveform import columns
from ritmelli.audio.waveform_test import noise
from ritmelli.kernel import Emit, Event

A = DrawWaveform("a.webm")
B = DrawWaveform("b.webm")
C = DrawWaveform("c.webm")


class StuckPipe(Frozen):
    def read(self, frames: int) -> NDArray[np.float32]:
        super().read(frames)
        return np.zeros((frames, CHANNELS), np.float32)


class ClosedAfterTheReader(StuckPipe):
    def close(self) -> None:
        super().close()
        for thread in threading.enumerate():
            if thread.name == "ritmelli-waveform":
                thread.join(1)


@pytest.fixture(autouse=True)
def no_sound_attached(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(run, "_attached", None)


def attached(
    request: pytest.FixtureRequest,
    fed: OpenDecoder,
    drawn: Callable[[str], Decoder],
    post: Emit,
) -> Sound:
    sound = Sound(
        lambda: None, no_dll, fed, drawn, 12000, Realtime(), run.on_event, None, None
    )
    run.attach(sound, post, lambda _stream, _done: lambda: None)
    request.addfinalizer(sound.stop)
    return sound


def encoded(found: NDArray[np.uint8]) -> str:
    return b64encode(found.tobytes()).decode("ascii")


def test_the_executor_frees_its_rail_and_a_stop_fails_each_waveform_asked_once(
    request: pytest.FixtureRequest,
) -> None:
    stuck, spare = ClosedAfterTheReader(), Tape(music(0.5), None)
    emitted = list[Event]()
    sound = attached(request, opener(), drawer(stuck, spare), list[Event]().append)
    sound.start()
    ours = [t for t in threading.enumerate() if t.name == "ritmelli-waveform"]
    run.draw_waveform(A, emitted.append)
    assert stuck.reading.wait(1)
    run.draw_waveform(B, emitted.append)
    run.draw_waveform(C, emitted.append)
    waiting, began = list(emitted), time.monotonic()
    sound.stop()
    took, alive = time.monotonic() - began, [t.is_alive() for t in ours]
    spare_closed = spare.closed.is_set()
    assert (waiting, took < 1, alive, spare_closed) == ([], True, [False], False)
    assert sorted(emitted, key=str) == [
        WaveformFailed(A, "stopped"),
        WaveformFailed(B, "stopped"),
        WaveformFailed(C, "stopped"),
    ]


def test_a_file_that_would_not_open_fails_and_the_next_comes_drawn_in_base64(
    request: pytest.FixtureRequest,
) -> None:
    file = np.random.default_rng(1).normal(0, 0.1, (18000, CHANNELS))
    file = file.astype(np.float32)
    drawn = drawer(OSError("no such file"), Tape(file, None))
    attached(request, opener(), drawn, list[Event]().append).start()
    events = SimpleQueue[Event]()
    run.draw_waveform(A, events.put)
    failed = events.get(timeout=1)
    run.draw_waveform(B, events.put)
    whole = encoded(columns(file.mean(axis=1), 12000))
    assert failed == WaveformFailed(A, "no such file")
    assert events.get(timeout=1) == WaveformDrawn(B, whole)


def test_a_stream_comes_with_the_waveform_either_feeder_kept_or_fails_with_none(
    request: pytest.FixtureRequest,
) -> None:
    played = DrawWaveform("youtube:a", kept=True)
    next_up = DrawWaveform("youtube:b", kept=True)
    other = DrawWaveform("youtube:c", kept=True)
    brief, audio = noise(0.5, 1), noise(1.5, 2)
    tapes = (Tape(brief, None), Tape(audio, None), Tape(audio, None))
    sound = attached(request, opener(*tapes), drawer(), list[Event]().append)
    sound.start()
    sound.feed(0, Feed(1, "https://a?sig=1", 0.0, False, False, "youtube:a"))
    sound.send(Load(7, 0, 1, 0.0))
    assert tapes[0].closed.wait(1)
    sound.feed(1, Feed(1, "https://a?sig=2", 0.0, False, False, "youtube:a"))
    sound.send(Load(8, 1, 1, 0.0))
    assert tapes[1].closed.wait(1)
    sound.feed(0, Feed(2, "https://b?sig=1", 0.0, False, False, "youtube:b"))
    sound.send(Load(9, 0, 2, 0.0))
    assert tapes[2].closed.wait(1)
    events, whole = SimpleQueue[Event](), encoded(columns(audio.mean(axis=1), RATE))
    run.draw_waveform(played, events.put)
    assert events.get(timeout=1) == WaveformDrawn(played, whole)
    run.draw_waveform(next_up, events.put)
    assert events.get(timeout=1) == WaveformDrawn(next_up, whole)
    run.draw_waveform(other, events.put)
    failed = WaveformFailed(other, "no waveform of the stream was kept")
    assert events.get(timeout=1) == failed


def test_of_three_waveforms_asked_before_the_thread_took_one_the_two_older_fail(
    request: pytest.FixtureRequest,
) -> None:
    events, drawn = SimpleQueue[Event](), drawer(Tape(music(), None))
    sound = attached(request, opener(), drawn, list[Event]().append)
    for each in (A, B, C):
        run.draw_waveform(each, events.put)
    sound.start()
    assert [events.get(timeout=1) for _ in range(3)] == [
        WaveformFailed(A, "superseded"),
        WaveformFailed(B, "superseded"),
        WaveformDrawn(C, ""),
    ]


def test_the_file_of_a_waveform_is_released_once_its_decoder_closed(
    request: pytest.FixtureRequest,
) -> None:
    tape, posted = Tape(music(0.5), None), SimpleQueue[tuple[Event, bool]]()

    def post(event: Event) -> None:
        posted.put((event, tape.closed.is_set()))

    attached(request, opener(), drawer(tape), post).start()
    run.draw_waveform(A, list[Event]().append)
    assert posted.get(timeout=1) == (FileReleased("a.webm"), True)
