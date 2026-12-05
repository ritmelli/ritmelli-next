from dataclasses import dataclass

from ritmelli.features.library.state import Tempo
from ritmelli.kernel import Event, Role, shown, slice_
from ritmelli.sources.effects import AlbumTrack, Similar


@dataclass(frozen=True)
class VideoTempo:
    ref: str
    tempo: Tempo | None


@dataclass(frozen=True)
class VideoAlbumTrack:
    ref: str
    track: AlbumTrack | None


@slice_
@dataclass(frozen=True)
class AutoplayState:
    on: bool = shown(True, to={Role.PHONE})
    refused: tuple[str, ...] = ()
    analyzed: tuple[VideoTempo, ...] = ()
    analyzing: str | None = None
    looked_up: tuple[VideoAlbumTrack, ...] = ()
    failed_lookups: tuple[Similar, ...] = ()


@dataclass(frozen=True)
class SimilarAsked(Event, feature="autoplay"): ...
