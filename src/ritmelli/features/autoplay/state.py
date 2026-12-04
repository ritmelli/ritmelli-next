from dataclasses import dataclass

from ritmelli.features.library.state import Tempo
from ritmelli.kernel import Event, Role, shown, slice_


@dataclass(frozen=True)
class VideoTempo:
    ref: str
    tempo: Tempo | None


@slice_
@dataclass(frozen=True)
class AutoplayState:
    on: bool = shown(True, to={Role.PHONE})
    refused: tuple[str, ...] = ()
    analyzed: tuple[VideoTempo, ...] = ()
    analyzing: str | None = None


@dataclass(frozen=True)
class SimilarAsked(Event, feature="autoplay"): ...
