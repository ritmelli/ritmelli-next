from dataclasses import dataclass
from typing import Literal

from ritmelli.audio.effects import Plan
from ritmelli.features.queue.state import Entry
from ritmelli.kernel import Event, slice_


@dataclass(frozen=True)
class Armed:
    entry: Entry
    plan: Plan


@slice_
@dataclass(frozen=True)
class TransitionState:
    coming: Plan | None = None
    done: Plan | None = None
    stage: Literal[
        "idle", "waiting", "due", "finding", "planning", "armed", "overlap"
    ] = "idle"
    qid: str | None = None
    armed: Armed | None = None


@dataclass(frozen=True)
class DeckChanged(Event, feature="transition"):
    moved: bool


@dataclass(frozen=True)
class NextChanged(Event, feature="transition"):
    swapped: bool = False
