from dataclasses import dataclass

from ritmelli.kernel import Event, Role, shown, slice_


@slice_
@dataclass(frozen=True)
class AutoplayState:
    on: bool = shown(True, to={Role.PHONE})
    refused: tuple[str, ...] = ()


@dataclass(frozen=True)
class SimilarAsked(Event, feature="autoplay"): ...
