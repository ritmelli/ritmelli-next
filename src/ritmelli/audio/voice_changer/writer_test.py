import threading
from collections import deque
from collections.abc import Callable
from itertools import cycle

import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.voice_changer.tuning import BATCH
from ritmelli.audio.voice_changer.writer import Converting, Writer

TICKS_PER_S = 128
READ = 375
CUSHION_FRAMES = 5760
HALF_THE_TRACK = 8192
EMPTY = np.zeros(0, np.float32)
pytestmark = pytest.mark.timeout(5)


def ramp(frames: int) -> NDArray[np.float32]:
    return np.arange(1, frames + 1, dtype=np.float32)


def late_by_a_frame(voice: NDArray[np.float32]) -> NDArray[np.float32]:
    return np.concatenate((voice[:1], voice[:-1]))


def chunks(voice: NDArray[np.float32], size: int) -> list[NDArray[np.float32]]:
    return [voice[start : start + size] for start in range(0, len(voice), size)]


class Track:
    def __init__(self, mic: list[NDArray[np.float32]], rate: int, reader: bool) -> None:
        self.chunks = deque(mic)
        self.rate = rate
        self.reader = reader
        self.ticks = 0
        self.closed = False
        self.ticked = threading.Condition()
        self.written = np.zeros(0, np.float32)
        self.writes: list[tuple[int, int]] = []
        self.switched: list[tuple[int, bool]] = []
        self.beats: list[int] = []
        self.heard = np.zeros(0, np.float32)
        self.start = 0
        self.at = -1

    def now(self) -> float:
        return self.ticks / TICKS_PER_S

    def wait_for_tick(self, tick: int) -> None:
        with self.ticked:
            self.ticked.wait_for(lambda: self.ticks >= tick or self.closed, 5)

    def close(self) -> None:
        with self.ticked:
            self.closed = True
            self.ticked.notify_all()

    def voice(self) -> tuple[tuple[NDArray[np.float32], ...], int]:
        with self.ticked:
            self.ticks += 1
            self.ticked.notify_all()
        if self.reader and self.switched and self.switched[-1][1]:
            self._read()
        chunk = self.chunks.popleft() if self.chunks else EMPTY
        return ((chunk,) if len(chunk) else ()), self.rate

    def voice_track_on(self, on: bool) -> None:
        if on:
            self.start = len(self.written)
        self.switched.append((self.ticks, on))

    def voice_track_heartbeat(self) -> None:
        self.beats.append(self.ticks)

    def voice_track_write(self, samples: NDArray[np.float32]) -> int:
        self.written = np.concatenate((self.written, samples))
        self.writes.append((self.ticks, len(samples)))
        return len(samples)

    def voice_track_queued(self) -> int:
        return len(self.written) - self.at if self.at >= 0 else 0

    def _read(self) -> None:
        if self.at < 0:
            behind = len(self.written) - self.start
            self.at = self.start if behind <= HALF_THE_TRACK else len(self.written)
        taken = self.written[self.at : self.at + READ]
        self.at += len(taken)
        silence = np.zeros(READ - len(taken), np.float32)
        self.heard = np.concatenate((self.heard, taken, silence))


class Paced:
    def __init__(self, track: Track, takes: dict[int, int]) -> None:
        self.track = track
        self.takes = takes
        self.entered: list[int] = []
        self.in_daemon = False

    def convert(self, batch: NDArray[np.float32]) -> NDArray[np.float32]:
        self.in_daemon = threading.current_thread().daemon
        take = self.takes.get(len(self.entered), 0)
        self.entered.append(self.track.ticks)
        self.track.wait_for_tick(self.track.ticks + take)
        return batch


class Realtime:
    def __init__(self) -> None:
        self.threads: list[threading.Thread] = []
        self.left = threading.Semaphore(0)

    def __call__(self) -> Callable[[], None]:
        self.threads.append(threading.current_thread())
        return self.left.release


def run(track: Track, converter: Converting, until: int) -> tuple[Writer, list[str]]:
    said: list[str] = []
    realtime = Realtime()
    writer = Writer(track, converter, said.append, realtime)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr("ritmelli.audio.voice_changer.writer.monotonic", track.now)
        writer.run(lambda: track.ticks < until)
    track.close()
    assert all(realtime.left.acquire(timeout=2) for _ in range(2))
    assert len(set(realtime.threads)) == 2
    return writer, said


def test_the_whole_cushion_plays_first_then_the_voice_in_order_and_whole() -> None:
    voice = ramp(6 * int(BATCH))
    track = Track(chunks(voice, READ), 48000, reader=True)
    writer, said = run(track, Paced(track, {}), 100)
    on = track.switched[0][0]
    assert said == ["ready"]
    assert track.writes[:2] == [(on, CUSHION_FRAMES), (on + 1, int(BATCH))]
    assert track.written.dtype == np.float32
    cushion = np.zeros(CUSHION_FRAMES, np.float32)
    wanted = np.concatenate((cushion, late_by_a_frame(voice)))
    assert np.array_equal(track.heard[: len(wanted)], wanted)
    assert track.beats == list(range(on, 101))
    assert (writer.stats.batches, writer.stats.dry_outs) == (6, 2)


def test_a_microphone_at_44_1_khz_turns_into_48_khz() -> None:
    track = Track([np.zeros(1764, np.float32)] * 201, 44100, reader=False)
    converter = Paced(track, {})
    writer, _ = run(track, converter, 230)
    assert (len(converter.entered), writer.stats.mic_rate) == (100, 44100)


class Breaks(Paced):
    def convert(self, batch: NDArray[np.float32]) -> NDArray[np.float32]:
        if self.entered:
            raise RuntimeError("the card is gone")
        return super().convert(batch)


def test_an_error_of_the_conversion_turns_the_track_off_and_keeps_the_reason() -> None:
    track = Track(chunks(ramp(4 * int(BATCH)), READ), 48000, reader=True)
    writer, _ = run(track, Breaks(track, {}), 200)
    assert writer.error == "RuntimeError: the card is gone"
    assert [on for _, on in track.switched] == [True, False]
    assert track.ticks < 3 * BATCH / READ


def test_stopping_turns_the_track_off_in_the_turn_it_comes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    timings = cycle([1.0, 1.0 + 2**-11])
    monkeypatch.setattr(
        "ritmelli.audio.voice_changer.writer.perf_counter", timings.__next__
    )
    track = Track(chunks(ramp(8 * int(BATCH)), READ), 48000, reader=True)
    writer, _ = run(track, Paced(track, {}), 40)
    assert writer.error is None
    assert track.switched[-1] == (40, False)
    assert writer.stats.convert_ms_max == 1000 / 2048
