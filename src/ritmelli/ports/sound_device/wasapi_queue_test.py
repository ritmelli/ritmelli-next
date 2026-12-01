import sys
from collections.abc import Callable

import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.ports.sound_device import wasapi
from ritmelli.ports.sound_device.wasapi_test import Sd, no_com

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="Windows audio devices")

Callback = Callable[[NDArray[np.float32], int, object, object], None]


def opened(
    monkeypatch: pytest.MonkeyPatch, voice_blocks: int
) -> tuple[wasapi.Wasapi, Callback, Callback]:
    no_com(monkeypatch)
    sd = Sd(1, 2)
    device = wasapi.open_devices(sd, "IN 1", "default", voice_blocks).device
    mic, headphones = (stream.settings["callback"] for stream in sd.streams)
    return device, mic, headphones


def block(level: float) -> NDArray[np.float32]:
    return np.full((480, 2), level, np.float32)


def played(headphones: Callback, times: int) -> list[set[float]]:
    out = block(7.0)
    heard: list[set[float]] = []
    for _ in range(times):
        headphones(out, 480, None, None)
        heard.append(set(out.ravel().tolist()))
    return heard


def test_the_mic_queues_a_copy_of_its_mean_up_to_the_voice_blocks_given(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    device, mic, _ = opened(monkeypatch, 2)
    indata = np.zeros((480, 4), np.float32)
    for level in (1.0, 2.0, 3.0):
        indata[:, 1] = 4 * level
        mic(indata, 480, None, None)
    indata[:] = 9.0
    voice = [device.voice() for _ in range(3)]
    shown = [None if v is None else (v.shape, set(v.tolist())) for v in voice]
    assert shown == [((480,), {2.0}), ((480,), {3.0}), None]


def test_one_buffer_rewritten_before_the_callback_plays_as_two_blocks_then_zeros(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    device, _, headphones = opened(monkeypatch, 2)
    rendered = block(1.0)
    device.headphones(rendered)
    rendered[:] = 2.0
    device.headphones(rendered)
    rendered[:] = 3.0
    assert played(headphones, 3) == [{1.0}, {2.0}, {0.0}]


def test_with_every_slot_full_the_new_block_is_lost_and_the_queued_ones_stay(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    device, _, headphones = opened(monkeypatch, 2)
    for level in (1.0, 2.0, 3.0):
        device.headphones(block(level))
    assert played(headphones, 3) == [{1.0}, {2.0}, {0.0}]
