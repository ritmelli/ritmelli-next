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
from ritmelli.ports.analysis.tuning import END_READ_S, START_READ_S
from ritmelli.ports.ffmpeg.run import decoder


def heard(source: Decoder, loudness: Loudness) -> Iterator[NDArray[np.float32]]:
    while (block := source.read(BLOCK)) is not None:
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


def main(_args: Sequence[str]) -> int:
    try:
        asked = json.loads(sys.stdin.readline())
        answer = analyzed(decoder(Path(asked["ffmpeg"])), asked["stream"])
    except Exception as error:
        answer = {"error": f"{type(error).__name__}: {error}"}
    print(json.dumps(answer))
    return 0
