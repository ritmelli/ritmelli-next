import io
from collections.abc import Sequence

import pytest

from ritmelli.ports.ffmpeg import run
from ritmelli.ports.ffmpeg.run_test import FFMPEG

STREAM = "https://example.com/videoplayback"
SAID = "Input #0, matroska,webm, from '{}':\n  Duration: {}, start: 0.0, bitrate: 133 kb/s\n"
TAGGED = (
    "Input #0, wav, from '{}':\r\n  Metadata:\r\n"
    "    comment         : Duration: 00:59:59.00\r\n"
    "                    :   Duration: 00:59:58.00\r\n"
    "  Duration: {}, bitrate: 1411 kb/s\r\n"
)
Opened = list[tuple[list[str], float]]


class Said:
    def __init__(self, text: str) -> None:
        self.stdout = io.BytesIO(text.encode())


def probed(
    monkeypatch: pytest.MonkeyPatch, duration: str, said: str = SAID
) -> tuple[float | None, Opened]:
    opened: Opened = []

    def spawn(argv: Sequence[str], timeout: float) -> Said:
        opened.append((list(argv), timeout))
        return Said(said.format(STREAM, duration))

    monkeypatch.setattr(run, "spawn_below_normal_with_stderr", spawn)
    return run.duration_of(FFMPEG, STREAM, 180.0), opened


def test_the_duration_is_the_one_ffmpeg_says_when_it_opens_the_stream(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    found, opened = probed(monkeypatch, "01:02:03.46")
    head = [str(FFMPEG), "-nostdin", "-hide_banner", *run.network(STREAM)]
    assert found == pytest.approx(3723.46)
    assert opened == [([*head, "-i", STREAM], 180.0)]


def test_a_stream_ffmpeg_gives_no_duration_has_none(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert probed(monkeypatch, "N/A")[0] is None


def test_a_tag_that_says_duration_before_the_duration_line_is_not_read(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert probed(monkeypatch, "00:00:05.00", TAGGED)[0] == 5.0
