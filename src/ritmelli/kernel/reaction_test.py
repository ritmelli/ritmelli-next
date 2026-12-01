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


@dataclass(frozen=True)
class Ticked(Event):
    pass


class Loaded(Event):
    of: Resolve = Resolve("")


def reaction(event: str, returns: str = "") -> str:
    return REACTION.format(event=event, returns=returns)


def test_a_feature_reacts_to_the_events_of_its_effects_and_to_its_own(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    files = {
        "queue/on_resolved.py": reaction("Resolved"),
        "queue/on_track_ended.py": reaction("TrackEnded", "QueueEmptied(),"),
    }
    registry = discover(features(tmp_path, monkeypatch, "planted_reacts", files))
    ended = registry.reactions["queue", TrackEnded]
    assert set(registry.reactions) == {("queue", Resolved), ("queue", TrackEnded)}
    assert ended is import_module("planted_reacts.features.queue.on_track_ended").react
    assert ended(State(), TrackEnded()).events == (QueueEmptied(),)


def test_a_reaction_to_an_event_of_another_feature_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    foreign = {"autoplay/on_track_ended.py": reaction("TrackEnded")}
    unowned = {"queue/on_ticked.py": reaction("Ticked")}
    with pytest.raises(TypeError) as refused:
        discover(features(tmp_path, monkeypatch, "planted_foreign", foreign))
    with pytest.raises(TypeError) as nobody:
        discover(features(tmp_path, monkeypatch, "planted_unowned", unowned))
    assert str(refused.value) == (
        "features/autoplay/on_track_ended.py: TrackEnded belongs to features/queue."
        " One event, one feature. React to the event that feature emits."
    )
    assert str(nobody.value) == (
        "features/queue/on_ticked.py: Ticked has no `of` and no feature."
        ' Write class Ticked(Event, feature="<feature>").'
    )


def test_a_reaction_sits_in_the_file_named_for_its_event(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    both = reaction("Resolved") + reaction("TrackEnded")
    planted = {
        "planted_misnamed": {"queue/on_resolve.py": reaction("Resolved")},
        "planted_elsewhere": {"queue/skip.py": reaction("Resolved")},
        "planted_two_reactions": {"queue/on_resolved.py": reaction("Resolved") * 2},
        "planted_two_events": {"queue/on_resolved.py": both},
        "planted_in_ops": {"queue/ops/on_resolved.py": reaction("Resolved")},
    }
    refusals: list[str] = []
    for package, files in planted.items():
        with pytest.raises(TypeError) as refused:
            discover(features(tmp_path, monkeypatch, package, files))
        refusals.append(str(refused.value))
    assert refusals == [
        "features/queue/on_resolve.py reacts to Resolved. Name the file on_resolved.py.",
        (
            "features/queue/skip.py reacts to Resolved."
            " Move it to features/queue/on_resolved.py."
        ),
        "features/queue/on_resolved.py has two reactions to Resolved. Keep one.",
        (
            "features/queue/on_resolved.py reacts to TrackEnded."
            " Move it to features/queue/on_track_ended.py."
        ),
        (
            "features/queue/ops/on_resolved.py reacts to Resolved."
            " Move it to features/queue/on_resolved.py."
        ),
    ]


def test_a_result_event_with_no_dataclass_is_left_to_pyright(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    files = {"queue/on_loaded.py": reaction("Loaded")}
    registry = discover(features(tmp_path, monkeypatch, "planted_loaded", files))
    assert set(registry.reactions) == {("queue", Loaded)}
