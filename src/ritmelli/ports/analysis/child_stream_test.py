import io
import json
import sys
from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray

from ritmelli.audio.feeder import Decoder, OpenDecoder
from ritmelli.audio.feeder_test import Tape
from ritmelli.audio.messages import RATE
from ritmelli.ports.analysis import child
from ritmelli.ports.analysis.child_test import music, stereo

STREAM = "https://example.com/videoplayback"


class Counted:
    def __init__(self, audio: NDArray[np.float32], seconds: float) -> None:
        self.seconds = seconds
        self.frames = 0
        self.tape = Tape(audio[round(seconds * RATE) :], None)

    def read(self, frames: int) -> NDArray[np.float32] | None:
        block = self.tape.read(frames)
        self.frames += 0 if block is None else len(block)
        return block

    def close(self) -> None:
        self.tape.close()


def seeking(audio: NDArray[np.float32], opened: list[Counted]) -> OpenDecoder:
    def open_decoder(stream: str, seconds: float) -> Decoder:
        opened.append(Counted(audio, seconds))
        return opened[-1]

    return open_decoder


def reads(opened: list[Counted]) -> list[tuple[float, float, bool]]:
    return [
        (each.seconds, each.frames / RATE, each.tape.closed.is_set()) for each in opened
    ]


def test_a_stream_of_240_s_is_read_25_s_from_its_start_and_47_s_from_195_s(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    opened: list[Counted] = []
    audio = stereo(music(240.0, 120.0, 0.1), np.zeros(10 * RATE))

    def fake_decoder(ffmpeg: Path) -> OpenDecoder:
        return seeking(audio, opened)

    request = {"stream": STREAM, "ffmpeg": "ffmpeg.exe", "duration": 240}
    monkeypatch.setattr(child, "decoder", fake_decoder)
    monkeypatch.setattr(sys, "stdin", io.StringIO(f"{json.dumps(request)}\n"))
    assert child.main([]) == 0
    assert reads(opened) == [(0.0, 25.0, True), (195.0, 47.0, True)]
    answer = json.loads(capsys.readouterr().out)
    assert answer["lufs"] is None
    assert (answer["start"], answer["end"]) == pytest.approx((120.0, 120.0), abs=0.05)


def test_a_stream_shorter_than_45_s_has_its_end_read_from_its_start() -> None:
    opened: list[Counted] = []
    audio = stereo(music(30.0, 120.0, 0.1), np.zeros(10 * RATE))
    child.analyzed_ends(seeking(audio, opened), STREAM, 30.0)
    assert reads(opened) == [(0.0, 25.0, True), (0.0, 32.0, True)]
