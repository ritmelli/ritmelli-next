import math
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


class Levels:
    def __init__(self, decay: float) -> None:
        self.decay = decay
        self.now = {"track": 0.0, "mic": 0.0, "out": 0.0}

    def hear(self, key: str, block: NDArray[np.float32]) -> None:
        rms = math.sqrt(float(np.vdot(block, block)) / block.size)
        self.now[key] = max(rms, self.now[key] * self.decay)


class Laps:
    def __init__(self, buckets: int) -> None:
        self.counts = np.zeros(buckets, np.int64)
        self.max_ms = 0.0

    def add(self, seconds: float) -> None:
        ms = seconds * 1000
        self.max_ms = max(self.max_ms, ms)
        self.counts[min(int(ms), len(self.counts) - 1)] += 1

    def percentile(self, p: float) -> int:
        running = np.cumsum(self.counts)
        return int(np.searchsorted(running, p * int(running[-1])))


class Headroom:
    def __init__(self, rate: int) -> None:
        self.rate = rate
        self.min_ms: float | None = None
        self.dry_outs = 0

    def seen(self, frames: int) -> bool:
        ms = frames * 1000 / self.rate
        self.min_ms = ms if self.min_ms is None else min(self.min_ms, ms)
        dry = frames == 0
        if dry:
            self.dry_outs += 1
        return dry


@dataclass(frozen=True)
class Meter:
    frame: int
    seconds: float
    aired: int
    out_seconds: float
    track: float
    mic: float
    out: float
    ring: bool
    readers: int
    headroom_min_ms: float | None
    dry_outs: int
    lap_max_ms: float
