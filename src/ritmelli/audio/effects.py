from dataclasses import dataclass

from ritmelli.kernel import Effect, Event


@dataclass(frozen=True)
class SetMusicGain(Effect):
    level: float


@dataclass(frozen=True)
class LoadDeck(Effect):
    stream: str


@dataclass(frozen=True)
class DeckStarted(Event):
    of: LoadDeck
    frame: int


@dataclass(frozen=True)
class DeckFailed(Event):
    of: LoadDeck
    reason: str


@dataclass(frozen=True)
class StopDeck(Effect): ...
