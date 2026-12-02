import threading
from collections.abc import Callable
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.feeder import Decoder, OpenDecoder
from ritmelli.audio.messages import CHANNELS, RATE
from ritmelli.ports.ffmpeg.tuning import EXIT_S, FREEZE_S, WAVE_RATE
from ritmelli.ports.process.child import Child, spawn, spawn_below_normal

FRAME_BYTES = CHANNELS * np.dtype(np.float32).itemsize


def command(ffmpeg: Path, stream: str, seconds: float) -> list[str]:
    network = (
        [
            "-reconnect",
            "1",
            "-reconnect_streamed",
            "1",
            "-reconnect_delay_max",
            "4",
            "-reconnect_max_retries",
            "1",
            "-rw_timeout",
            str(int(FREEZE_S * 1e6)),
        ]
        if stream.startswith("http")
        else []
    )
    return [
        str(ffmpeg),
        "-nostdin",
        "-v",
        "error",
        *network,
        "-ss",
        str(seconds),
        "-i",
        stream,
        "-f",
        "f32le",
        "-ac",
        str(CHANNELS),
        "-ar",
        str(RATE),
        "-",
    ]


class FfmpegDecoder:
    def __init__(self, child: Child) -> None:
        self._child = child
        self._closing = threading.Lock()

    def read(self, frames: int) -> NDArray[np.float32] | None:
        raw = self._child.stdout.read(frames * FRAME_BYTES)
        raw = raw[: len(raw) - len(raw) % FRAME_BYTES]
        if raw:
            whole = len(raw) // FRAME_BYTES
            return np.frombuffer(raw, np.float32).reshape(whole, CHANNELS)
        code = self._child.wait(EXIT_S)
        if code == 0:
            return None
        raise RuntimeError(f"ffmpeg did not exit with code 0: {code}")

    def close(self) -> None:
        with self._closing:
            self._child.kill()
            self._child.wait(EXIT_S)


def decoder(ffmpeg: Path) -> OpenDecoder:
    def open_decoder(stream: str, seconds: float) -> Decoder:
        return FfmpegDecoder(spawn(command(ffmpeg, stream, seconds)))

    return open_decoder


def waveform_decoder(ffmpeg: Path) -> Callable[[str], Decoder]:
    def open_waveform(stream: str) -> Decoder:
        head = [str(ffmpeg), "-nostdin", "-v", "error", "-i", stream, "-vn"]
        tail = ["-f", "f32le", "-ac", str(CHANNELS), "-ar", str(int(WAVE_RATE)), "-"]
        return FfmpegDecoder(spawn_below_normal([*head, *tail]))

    return open_waveform
