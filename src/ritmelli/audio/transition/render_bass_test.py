from dataclasses import replace

import numpy as np
import pytest
from scipy import signal

from ritmelli.audio.core.splice import Splice
from ritmelli.audio.messages import RATE
from ritmelli.audio.transition.handover import Handover
from ritmelli.audio.transition.planner import VOLUME
from ritmelli.audio.transition.planner_test import GENERATION, kept, played, track
from ritmelli.audio.transition.render import Draft, render
from ritmelli.audio.transition.tuning import BASS_HZ


def test_incoming_bass_filter_reads_past_swap_with_envelope_limited_to_swap() -> None:
    start, end, begins = round(0.5 * RATE), round(0.8 * RATE), 120
    t = np.arange(RATE // 10, dtype=np.float32) / RATE
    kick = (0.5 * np.sin(2 * np.pi * 90 * t) * np.exp(-t / 0.03))[:, None]
    raw = np.zeros((2 * RATE - begins, 2), np.float32)
    raw[end - begins - 480 : end - begins - 480 + len(kick)] = kick
    plan = replace(VOLUME, hold_out=0.5, full_at=0.8, in_level=0.5, bass=(0.5, 0.8))
    splice, secs = Splice(200), np.arange(len(raw) + 1) / RATE
    hand = Handover(0.5, 0, begins)
    draft = Draft(hand, begins, raw.copy(), secs, 200, 2 * RATE, start, plan)
    render(kept(0.0, 0, track((200, 0.0))), 0.5, draft, (0.0, 1.0), splice, GENERATION)
    got = played(splice)[0]
    sos = signal.butter(2, BASS_HZ, output="sos", fs=RATE)
    low = signal.sosfiltfilt(sos, raw[:, 0], axis=0)
    axis = np.arange(begins, end)
    stays = np.interp(axis, (start, end), (1.0, 0.0))
    level = 0.5 + np.interp(axis, (start, end), (0.0, 0.5))
    expected = (raw[: end - begins, 0] - stays * low[: end - begins]) * level
    assert got[begins:end] == pytest.approx(expected, abs=1e-5)
    after = raw[end - begins : end - begins + 4000, 0]
    assert got[end : end + 4000] == pytest.approx(after, abs=1e-6)
