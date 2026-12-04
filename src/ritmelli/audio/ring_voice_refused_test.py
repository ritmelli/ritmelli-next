import numpy as np
import pytest

from ritmelli.audio.lap_test import Fake
from ritmelli.audio.lap_voice_test import Bench
from ritmelli.audio.messages import AudioCommand, ByApp, CutVoice, Preset, PresetTaken
from ritmelli.audio.ring_voice_by_app_test import Doubled


def answered(error: int, app: bytes, *commands: AudioCommand) -> tuple[Bench, Fake]:
    ring = Fake(5)
    ring.hz = 48000
    bench = Bench(ring)
    bench.chains |= {b"chain": Doubled(), b"refused": "refused 1"}
    bench.inbox.extend([*commands, Preset(1, b"fx", app)])
    bench.lap.run(0.0)
    bench.lap.run(0.01)
    ring.answer, ring.waiting = (2, error), 0
    ring.spoken = (np.full(480, 0.25, np.float32),)
    ring.fx_spoken = (np.full(480, 0.125, np.float32),)
    bench.lap.run(0.02)
    return bench, ring


def beats(ring: Fake) -> list[object]:
    return [mute for call, mute in ring.calls if call == "heartbeat"]


def game(ring: Fake) -> list[object]:
    return [value for call, value in ring.calls if call == "write"][-3:]


@pytest.mark.parametrize(
    ("error", "app", "by_app", "in_game", "heard"),
    [
        (1, b"chain", "chain", 0.5, 0.5),
        (1, b"gone", "missing", 0.0, 0.25),
        (1, b"refused", "none", 0.0, 0.25),
        (0, b"chain", "none", 0.0, 0.125),
    ],
)
def test_only_a_refusal_of_the_filter_with_a_chain_sends_the_voice_by_app_to_the_game(
    error: int, app: bytes, by_app: ByApp, in_game: float, heard: float
) -> None:
    bench, ring = answered(error, app)
    taken = [event for event in bench.events if isinstance(event, PresetTaken)]
    assert taken == [PresetTaken(1, error, by_app)]
    assert (beats(ring)[-1], game(ring)) == (by_app == "chain", [in_game, 0.0, 0.0])
    assert bench.heard() == [heard]


def test_with_the_voice_cut_the_voice_by_app_reaches_only_the_headphones() -> None:
    bench, ring = answered(1, b"chain", CutVoice(on=True))
    assert (game(ring), bench.heard()) == ([0.0] * 3, [0.5])


def test_a_new_preset_gives_the_raw_voice_back_before_the_filter_answers() -> None:
    bench, ring = answered(1, b"chain")
    bench.chains[b"next"] = Doubled()
    bench.inbox.append(Preset(2, b"next fx", b"next"))
    ring.waiting = 0
    bench.lap.run(0.03)
    ring.waiting, ring.spoken = 0, (np.full(480, 0.25, np.float32),)
    bench.lap.run(0.04)
    assert (beats(ring)[-2:], game(ring)) == ([True, False], [0.0] * 3)
    assert bench.heard() == [0.5, 0.25]
