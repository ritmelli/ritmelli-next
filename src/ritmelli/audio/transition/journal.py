import contextlib
import json
import math
import time
from collections.abc import Mapping
from dataclasses import asdict
from datetime import date, timedelta
from pathlib import Path
from statistics import fmean

from ritmelli.audio.effects import Plan
from ritmelli.audio.feeder import Kept
from ritmelli.audio.messages import BLOCK, RATE
from ritmelli.audio.transition.choice import choice
from ritmelli.audio.transition.ending import ending
from ritmelli.audio.transition.levels import levels, second
from ritmelli.audio.transition.planner import Planned
from ritmelli.audio.transition.tuning import JOURNAL_DAYS

BLOCKS_A_TENTH = RATE // BLOCK // 10


def portrait(out: Kept) -> list[float]:
    power, tenth = [rms * rms for _, _, rms in levels(out)], BLOCKS_A_TENTH
    means = [
        fmean(power[max(0, end - tenth) : end]) for end in range(len(power), 0, -tenth)
    ]
    return [round(10 * math.log10(mean + 1e-12), 1) for mean in reversed(means)]


def line(
    out: Kept, planned: Planned | Plan, took: float, seconds: float
) -> dict[str, object]:
    ahead = volume_at = volume_ahead = None
    if isinstance(planned, Planned):
        ahead, planned = planned.plan.at - seconds, planned.plan
    if (end := ending(levels(out))) is not None:
        volume_at = choice(end).cross
        volume_ahead = volume_at - seconds
    return {
        "plan": asdict(planned),
        "file_end": second(out, len(out.blocks)),
        "portrait": portrait(out),
        "took": took,
        "ahead": ahead,
        "volume_at": volume_at,
        "volume_ahead": volume_ahead,
    }


def write(folder: Path, now: float, fields: Mapping[str, object]) -> None:
    day = date(*time.localtime(now)[:3])
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / f"{day}.jsonl").open("ab") as journal:
        journal.write((json.dumps({"time": now, **fields}) + "\n").encode())
    prune(folder, day)


def prune(folder: Path, today: date) -> None:
    oldest = f"{today - timedelta(days=int(JOURNAL_DAYS))}.jsonl"
    for day in folder.glob("*.jsonl"):
        if day.name < oldest:
            with contextlib.suppress(OSError):
                day.unlink()
