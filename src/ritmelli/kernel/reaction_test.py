from dataclasses import dataclass
from importlib import import_module
from pathlib import Path

import pytest

from ritmelli.kernel import Effect, Event, State
from ritmelli.kernel.command import discover
from ritmelli.kernel.command_test import features

REACTION = """
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.kernel.reaction_test import QueueEmptied, {event}


@on({event})
def react(state: State, _event: {event}, /) -> Outcome[Result]:
    return Outcome(state, events=({returns}))
"""


@dataclass(frozen=True)
class Resolve(Effect):
    ref: str


@dataclass(frozen=True)
class Resolved(Event):
    of: Resolve


@dataclass(frozen=True)
class TrackEnded(Event, feature="queue"):
    pass


@dataclass(frozen=True)
class QueueEmptied(Event, feature="autoplay"):
    pass


def reaction(event: str, returns: str = "") -> str:
    return REACTION.format(event=event, returns=returns)


def test_a_feature_reacts_to_the_events_of_its_effects_and_to_its_own(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    files = {
        "queue/on_resolved.py": reaction("Resolved"),
        "queue/on_track_ended.py": reaction("TrackEnded", "QueueEmptied(),"),
        "autoplay/on_resolved.py": reaction("Resolved"),
    }
    registry = discover(features(tmp_path, monkeypatch, "planted_reacts", files))
    ended = registry.reactions["queue", TrackEnded]
    assert set(registry.reactions) == {
        ("queue", Resolved),
        ("queue", TrackEnded),
        ("autoplay", Resolved),
    }
    assert ended is import_module("planted_reacts.features.queue.on_track_ended").react
    assert ended(State(), TrackEnded()).events == (QueueEmptied(),)


def test_a_reaction_to_an_event_of_another_feature_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    files = {"autoplay/on_track_ended.py": reaction("TrackEnded")}
    with pytest.raises(TypeError) as refused:
        discover(features(tmp_path, monkeypatch, "planted_foreign", files))
    assert str(refused.value) == (
        "features/autoplay/on_track_ended.py: TrackEnded belongs to features/queue."
        " One event, one feature. React to the event that feature emits."
    )


def test_a_reaction_sits_in_the_file_named_for_its_event(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    misnamed = {"queue/on_resolve.py": reaction("Resolved")}
    unmarked = {"queue/on_resolved.py": "def resolved() -> None: ...\n"}
    with pytest.raises(TypeError) as wrong:
        discover(features(tmp_path, monkeypatch, "planted_misnamed", misnamed))
    with pytest.raises(TypeError) as empty:
        discover(features(tmp_path, monkeypatch, "planted_unmarked", unmarked))
    assert str(wrong.value) == (
        "features/queue/on_resolve.py reacts to Resolved. Name the file on_resolved.py."
    )
    assert str(empty.value) == (
        "features/queue/on_resolved.py has no reaction."
        " Write @on(Resolved) over the function that handles the event."
    )
