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


@dataclass(frozen=True)
class MarkDeck(Effect):
    """DeckMarked comes once, at the block in which the deck plays second `seconds` of
    its track, or at its next block when it is already past it. A paused deck waits. A
    new MarkDeck replaces the one before, and a LoadDeck, a SeekDeck or a StopDeck takes
    it away. It never comes on an empty deck, nor when the track ends first."""

    seconds: float


@dataclass(frozen=True)
class DeckMarked(Event):
    """The deck reaches the second of the MarkDeck in `of` in the block at `frame` of
    the sound, or was already past it."""

    of: MarkDeck
    frame: int


@dataclass(frozen=True)
class SendVoicePreset(Effect):
    """The sound writes the preset of the voice effect to the ring, for the filter."""

    data: bytes


@dataclass(frozen=True)
class VoicePresetTaken(Event):
    """The filter answered the preset with error: 0 is taken."""

    of: SendVoicePreset
    error: int


@dataclass(frozen=True)
class MicRateChanged(Event, feature="voice"):
    """The filter reads the microphone at a new rate, in Hz above 0. A new ring or a
    new microphone sends it again, also with the same rate."""

    hz: int


@dataclass(frozen=True)
class FilterReaderLost(Event, feature="devices"):
    """No filter reads the ring any more."""


@dataclass(frozen=True)
class FilterReaderBack(Event, feature="devices"):
    """A filter reads the ring again."""


@dataclass(frozen=True)
class DrawWaveform(Effect):
    """The sound draws the waveform of the stream on a thread of its own."""

    stream: str


@dataclass(frozen=True)
class WaveformDrawn(Event):
    """columns holds the columns of the waveform in base64."""

    of: DrawWaveform
    columns: str


@dataclass(frozen=True)
class WaveformFailed(Event):
    """No waveform came from the stream, and reason says why."""

    of: DrawWaveform
    reason: str


@dataclass(frozen=True)
class FileReleased(Event, feature="library"):
    """The last reader the sound had on the stream closed, and its child exited: the
    deck, a waveform, or a quick sound from its request to its end."""

    stream: str


@dataclass(frozen=True)
class LoudnessMeasured(Event, feature="library"):
    """The loudness in LUFS of the whole track the LoadDeck put on the deck, read from
    second 0 to its end."""

    of: LoadDeck
    lufs: float


@dataclass(frozen=True)
class PlayQuickSound(Effect):
    """The stream plays over the music for `seconds`, or to its end when that comes
    first. It takes the gain and the duck of the music, and plays in the headphones
    when the music does. Eight play at once: a ninth stops the oldest, with no
    QuickSoundEnded for it. `tag` belongs to whoever asks, the ref of the record: it
    comes back in `of`, and the sound does not read it."""

    stream: str
    seconds: float
    tag: str


@dataclass(frozen=True)
class QuickSoundEnded(Event):
    """The quick sound in `of` ended by itself, or gave no sound and ended at once."""

    of: PlayQuickSound


@dataclass(frozen=True)
class SilenceQuickSounds(Effect):
    """Every quick sound stops at once, with no QuickSoundEnded."""


@dataclass(frozen=True)
class DuckMusic(Effect):
    """The music in the game goes down `db` decibels for `ms` milliseconds, then back
    by itself, on a ramp of one block each way; the headphones stay as they are. A new
    one replaces the one before, and zero in either ends it."""

    db: float
    ms: int


@dataclass(frozen=True)
class SendTestTone(Effect):
    """A beep of 0.4 s at 880 Hz and -18 dBFS, with a 20 ms ramp at each end, in what
    the game hears, not through the gain or the duck of the music. A new one starts it
    over. With the voice muted, nothing plays; muting the voice during the beep cuts
    the rest, which does not play when the voice comes back."""


@dataclass(frozen=True)
class SetMonitor(Effect):
    """On, the music plays in the headphones too, at the level it already has."""

    on: bool


@dataclass(frozen=True)
class SetMonitorGain(Effect):
    """The level of the music in the headphones, from 0 to 1, also while SetMonitor
    is off."""

    level: float


@dataclass(frozen=True)
class SetAutoLevel(Effect):
    """On, each track plays at one loudness, raised by at most 9 dB. Off, each plays
    as it came. The switch moves the gain of the track playing on a ramp."""

    on: bool


@dataclass(frozen=True)
class MuteVoice(Effect):
    """On, the voice no longer reaches the game. One's own voice in the headphones
    goes on."""

    on: bool


@dataclass(frozen=True)
class SetVoiceMonitor(Effect):
    """On, one's own voice plays in the headphones with the voice effect, also with
    SetMonitor off, at the level it already has."""

    on: bool


@dataclass(frozen=True)
class SetVoiceMonitorGain(Effect):
    """The level of one's own voice in the headphones, from 0 to 1, also while
    SetVoiceMonitor is off."""

    level: float
