import json
import sys
from collections import deque
from collections.abc import Iterator, Sequence
from itertools import islice
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.feeder import Decoder, Kept, OpenDecoder
from ritmelli.audio.loudness.meter import Loudness
from ritmelli.audio.messages import BLOCK, RATE
from ritmelli.audio.transition.beat_plan import long_grid
from ritmelli.audio.transition.choice import choice
from ritmelli.audio.transition.ending import beginning, ending
from ritmelli.audio.transition.levels import levels
from ritmelli.audio.transition.tuning import GRID_S
from ritmelli.ports.analysis.tuning import (
    ANALYZE_S,
    DURATION_SLACK_S,
    END_READ_S,
    START_READ_S,
)
from ritmelli.ports.ffmpeg.run import decoder, duration_of, over_http


def decoded(source: Decoder) -> Iterator[NDArray[np.float32]]:
    while (block := source.read(BLOCK)) is not None:
        yield block


def heard(source: Decoder, loudness: Loudness) -> Iterator[NDArray[np.float32]]:
    for block in decoded(source):
        loudness.hear(block)
        yield block


def kept(blocks: Sequence[NDArray[np.float32]]) -> Kept:
    return Kept(0, 0.0, 0, blocks, True, None)


def tempo(window: Kept, start: float, end: float) -> float | None:
    found = long_grid(window, start, end)
    if found is None or not found[1].firm:
        return None
    return found[1].bpm


def start_tempo(head: Kept) -> float | None:
    start = beginning(levels(head))
    return tempo(head, start, start + GRID_S)


def end_tempo(tail: Kept) -> float | None:
    end = ending(levels(tail))
    if end is None:
        return None
    cut = end.drop if choice(end).fade else end.end
    return tempo(tail, cut - GRID_S, cut)


def analyzed(open_decoder: OpenDecoder, stream: str) -> dict[str, float | None]:
    loudness = Loudness()
    read = heard(open_decoder(stream, 0.0), loudness)
    head = list(islice(read, round(START_READ_S * RATE / BLOCK)))
    tail = deque(head, maxlen=round(END_READ_S * RATE / BLOCK))
    tail.extend(read)
    return {
        "lufs": loudness.lufs(),
        "start": start_tempo(kept(head)),
        "end": end_tempo(kept([*tail])),
    }


def excerpt(
    open_decoder: OpenDecoder, stream: str, start: float, seconds: float
) -> Kept:
    source = open_decoder(stream, start)
    blocks = list(islice(decoded(source), round(seconds * RATE / BLOCK)))
    source.close()
    return kept(blocks)


def analyzed_ends(
    open_decoder: OpenDecoder, stream: str, duration: float
) -> dict[str, float | None]:
    tail_from = duration - END_READ_S
    tail_seconds = END_READ_S + DURATION_SLACK_S
    return {
        "lufs": None,
        "start": start_tempo(excerpt(open_decoder, stream, 0.0, START_READ_S)),
        "end": end_tempo(excerpt(open_decoder, stream, tail_from, tail_seconds)),
    }


def stream_duration(ffmpeg: Path, stream: str) -> float:
    if not (found := duration_of(ffmpeg, stream, ANALYZE_S)):
        raise ValueError("ffmpeg did not open the stream or found no duration in it")
    return found


def main(_args: Sequence[str]) -> int:
    try:
        asked = json.loads(sys.stdin.readline())
        ffmpeg, stream = Path(asked["ffmpeg"]), asked["stream"]
        open_decoder = decoder(ffmpeg)
        duration = asked.get("duration") or None
        if duration is None and over_http(stream):
            duration = stream_duration(ffmpeg, stream)
        if duration is None:
            answer = analyzed(open_decoder, stream)
        else:
            answer = analyzed_ends(open_decoder, stream, duration)
    except Exception as error:
        answer = {"error": f"{type(error).__name__}: {error}"}
    print(json.dumps(answer))
    return 0
