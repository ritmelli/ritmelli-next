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


def asked(
    monkeypatch: pytest.MonkeyPatch, request: object, said: float | None, seconds: float
) -> tuple[list[Counted], list[tuple[Path, str]]]:
    opened: list[Counted] = []
    probed: list[tuple[Path, str]] = []
    audio = stereo(music(seconds, 120.0, 0.1), np.zeros(10 * RATE))

    def fake_decoder(ffmpeg: Path) -> OpenDecoder:
        return seeking(audio, opened)

    def fake_duration(ffmpeg: Path, stream: str, limit: float) -> float | None:
        probed.append((ffmpeg, stream))
        return said

    monkeypatch.setattr(child, "decoder", fake_decoder)
    monkeypatch.setattr(child, "duration_of", fake_duration)
    monkeypatch.setattr(sys, "stdin", io.StringIO(f"{json.dumps(request)}\n"))
    return opened, probed


@pytest.mark.parametrize(
    ("given", "probed"),
    [
        (240, []),
        (None, [(Path("ffmpeg.exe"), STREAM)]),
        (0, [(Path("ffmpeg.exe"), STREAM)]),
    ],
)
def test_a_stream_of_240_s_is_read_25_s_from_its_start_and_47_s_from_195_s(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    given: float | None,
    probed: list[tuple[Path, str]],
) -> None:
    request = {"stream": STREAM, "ffmpeg": "ffmpeg.exe", "duration": given}
    opened, asked_ffmpeg = asked(monkeypatch, request, 240.0, 240.0)
    assert child.main([]) == 0
    assert reads(opened) == [(0.0, 25.0, True), (195.0, 47.0, True)]
    assert asked_ffmpeg == probed
    answer = json.loads(capsys.readouterr().out)
    assert answer["lufs"] is None
    assert (answer["start"], answer["end"]) == pytest.approx((120.0, 120.0), abs=0.05)


def test_a_stream_with_no_duration_in_it_fails_and_opens_no_decoder(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    request = {"stream": STREAM, "ffmpeg": "ffmpeg.exe"}
    opened, _ = asked(monkeypatch, request, None, 20.0)
    assert child.main([]) == 0
    error = "ValueError: ffmpeg found no duration in the stream"
    assert (capsys.readouterr().out, opened) == (f'{{"error": "{error}"}}\n', [])


def test_a_record_file_with_no_duration_is_read_whole_and_never_probed(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    request = {"stream": "one.flac", "ffmpeg": "ffmpeg.exe"}
    opened, probed = asked(monkeypatch, request, 240.0, 20.0)
    assert child.main([]) == 0
    assert (reads(opened), probed) == ([(0.0, 30.0, False)], [])
    assert json.loads(capsys.readouterr().out)["lufs"] == pytest.approx(-20.0, abs=0.1)
