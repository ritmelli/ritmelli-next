from dataclasses import dataclass

from ritmelli.features.playback.state import Track
from ritmelli.kernel import Role, shown, slice_


@dataclass(frozen=True)
class Entry:
    qid: str
    ref: str
    title: str


@slice_
@dataclass(frozen=True)
class QueueState:
    items: tuple[Entry, ...] = shown((), to={Role.PHONE, Role.REMOTE})
    history: tuple[Track, ...] = ()
