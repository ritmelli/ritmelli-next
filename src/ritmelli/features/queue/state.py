from dataclasses import dataclass

from ritmelli.features.playback.state import Track
from ritmelli.kernel import Role, shown, slice_


@dataclass(frozen=True)
class Entry:
    qid: str
    ref: str
    title: str
    duration: float | None = None
    channel: str | None = None
    thumb: str | None = None
    job: str | None = None
    album_title: str | None = None
    album_artist: str | None = None
    similar: bool = False
    pinned: bool = False


@slice_
@dataclass(frozen=True)
class QueueState:
    items: tuple[Entry, ...] = shown((), to={Role.PHONE, Role.REMOTE})
    history: tuple[Track, ...] = ()
    shuffle: bool = shown(False, to={Role.PHONE})
    built_order: tuple[str, ...] = ()
    played: tuple[str, ...] = ()
    stopped_empty: bool = False
    next_qid: int = 0
    seed: int = 0
