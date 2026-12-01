from dataclasses import dataclass

from ritmelli.kernel import Effect, Event


@dataclass(frozen=True)
class SetMusicGain(Effect):
    """The music plays at gain `level`, from 0 to 1."""

    level: float


@dataclass(frozen=True)
class LoadDeck(Effect):
    """The deck opens the stream and plays it from second `start`, repeat on or off.
    `lufs` is the loudness already measured for the track, or None. Each load brings
    its own."""

    stream: str
    start: float
    repeat: bool
    lufs: float | None


@dataclass(frozen=True)
class DeckStarted(Event):
    """The deck began to play at `frame` of the sound, at second `seconds` of the
    track."""

    of: LoadDeck
    frame: int
    seconds: float


@dataclass(frozen=True)
class DeckFailed(Event):
    """The LoadDeck in `of` played nothing, and `reason` says why."""

    of: LoadDeck
    reason: str


@dataclass(frozen=True)
class StopDeck(Effect):
    """The deck lets its track go and stays empty until the next LoadDeck."""


@dataclass(frozen=True)
class PauseDeck(Effect):
    """The deck stops at the next block. While it loads, it stops for real at its
    start second. On an empty deck, nothing stops."""


@dataclass(frozen=True)
class DeckPaused(Event):
    """The deck stopped at `frame` of the sound, at second `seconds` of the track:
    0.0 at once on an empty deck."""

    of: PauseDeck
    frame: int
    seconds: float


@dataclass(frozen=True)
class ResumeDeck(Effect):
    """The paused deck plays on from where it stopped, and the one paused while it
    loaded plays from its start second. On an empty deck, nothing plays."""


@dataclass(frozen=True)
class DeckResumed(Event):
    """The deck played on at `frame` of the sound, from second `seconds` of the
    track: 0.0 at once on an empty deck."""

    of: ResumeDeck
    frame: int
    seconds: float


@dataclass(frozen=True)
class SeekDeck(Effect):
    """The track on the deck plays from `seconds`, cut at its end. Paused, it stays
    paused; ended, it plays again. On an empty deck, nothing plays."""

    seconds: float


@dataclass(frozen=True)
class DeckMoved(Event):
    """One per SeekDeck, at `frame` of the sound and second `seconds` of the track:
    0.0 at once on an empty deck. At the end or past it, or when the decoder fails,
    DeckEnded follows. A LoadDeck before the first block after the SeekDeck still
    lets it out, before the DeckStarted of that load."""

    of: SeekDeck
    frame: int
    seconds: float


@dataclass(frozen=True)
class ReadPosition(Effect):
    """`tag` belongs to whoever asks, the ref of the track it means to measure: it
    comes back in `of`, and the sound does not read it."""

    tag: str


@dataclass(frozen=True)
class PositionRead(Event):
    """The second of the track on the deck when the sound read it: 0.0 on an empty
    deck."""

    of: ReadPosition
    seconds: float


@dataclass(frozen=True)
class RepeatDeck(Effect):
    """On, the track on the deck plays again from 0 at each end that comes, with no
    gap, as the sound thread decides. Turned on at the end, it plays nothing: send
    SeekDeck(0.0) too."""

    on: bool


@dataclass(frozen=True)
class DeckEnded(Event, feature="queue"):
    """The track that the LoadDeck in `of` put on the deck ended, repeat off, at
    `frame` of the sound and second `seconds`. `of` stays that LoadDeck after a
    SeekDeck: two DeckEnded with one `of` are two ends, as a SeekDeck at the end
    plays it again."""

    of: LoadDeck
    frame: int
    seconds: float
