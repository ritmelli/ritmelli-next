import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.lap_test import Fake
from ritmelli.audio.lap_voice_test import Bench
from ritmelli.audio.messages import MicRate, Preset, PresetTaken

RAW = np.full(480, 0.25, np.float32)


def fx(level: float) -> NDArray[np.float32]:
    return np.full(480, level, np.float32)


def speak(bench: Bench, ring: Fake, now: float, *levels: float) -> None:
    ring.spoken = (RAW,)
    ring.fx_spoken += tuple(fx(level) for level in levels)
    bench.lap.run(now)


def started(*rings: Fake) -> Bench:
    for ring in rings:
        ring.hz = 48000
    bench = Bench(*rings)
    bench.inbox.append(Preset(token=1, data=b"fx", app=b""))
    bench.lap.run(0.0)
    bench.lap.run(1.0)
    return bench


def test_preset_taken_waits_for_its_seq_and_a_newer_preset_drops_the_older() -> None:
    ring = Fake()
    bench = started(ring)
    bench.inbox.append(Preset(token=2, data=b"b", app=b""))
    bench.lap.run(2.0)
    ring.answer = (2, 0)
    bench.lap.run(3.0)
    ring.answer = (4, 0)
    bench.lap.run(4.0)
    written = [call for call in ring.calls if call[0] == "preset"]
    assert written == [("preset", b"fx"), ("preset", b"b")]
    assert list(bench.events) == [MicRate(hz=48000), PresetTaken(2, 0, "none")]


@pytest.mark.parametrize(("error", "heard"), [(0, 0.5), (3, 0.25)])
def test_a_taken_effect_brings_the_filter_voice_and_a_refused_one_the_raw(
    error: int, heard: float
) -> None:
    ring = Fake()
    ring.hz = 48000
    bench = Bench(ring)
    bench.inbox.append(Preset(token=4, data=b"fx", app=b""))
    for now, answer, level in [(0.0, 0, 0.75), (1.0, 0, 0.75), (2.0, 2, 0.5)]:
        ring.answer = (answer, error)
        speak(bench, ring, now, level)
    bench.device.voices.append(np.full(480, 0.125, np.float32))
    bench.lap.run(3.0)
    assert bench.heard() == [0.25, 0.25, heard] + ([] if error == 0 else [0.125])
    assert list(bench.events) == [MicRate(hz=48000), PresetTaken(4, error, "none")]


def test_the_empty_preset_taken_brings_the_raw_voice_back() -> None:
    ring = Fake()
    bench = started(ring)
    ring.answer = (2, 0)
    speak(bench, ring, 2.0, 0.5)
    bench.inbox.append(Preset(token=2, data=b"", app=b""))
    speak(bench, ring, 3.0, 0.5)
    speak(bench, ring, 4.0)
    ring.answer = (4, 0)
    speak(bench, ring, 5.0)
    assert bench.heard() == [0.5, 0.5, 0.25, 0.25]


def test_on_a_new_target_the_late_answer_counts_for_nothing() -> None:
    ring = Fake()
    bench = started(ring)
    bench.lap.port = (bench.device, 9)
    bench.lap.run(2.0)
    ring.answer = (2, 0)
    bench.inbox.append(Preset(token=2, data=b"fx", app=b""))
    speak(bench, ring, 3.0, 0.5)
    speak(bench, ring, 4.0, 0.5)
    ring.answer = (4, 0)
    speak(bench, ring, 5.0, 0.5)
    assert bench.heard() == [0.25, 0.25, 0.5]
    assert list(bench.events) == [
        MicRate(hz=48000),
        MicRate(hz=48000),
        PresetTaken(token=2, error=0, by_app="none"),
    ]


def test_a_new_ring_drops_the_taken_effect() -> None:
    ring, again = Fake(), Fake()
    bench = started(ring, again)
    ring.answer = (2, 0)
    speak(bench, ring, 2.0, 0.5)
    ring.broken = True
    bench.lap.run(3.0)
    bench.device.voices.append(np.full(480, 0.125, np.float32))
    bench.lap.run(3.5)
    speak(bench, again, 4.0, 0.5)
    assert bench.heard() == [0.5, 0.125, 0.25]
