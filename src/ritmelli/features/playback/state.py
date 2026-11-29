from dataclasses import dataclass

from ritmelli.kernel import Message, Role, shown, slice_


@dataclass(frozen=True)
class Track:
    ref: str
    title: str


@slice_
@dataclass(frozen=True)
class PlaybackState:
    track: Track | None = shown(None, to={Role.PHONE, Role.REMOTE})
    status: str = shown("idle", to={Role.PHONE, Role.REMOTE})
    error: Message | None = shown(None, to={Role.PHONE})
