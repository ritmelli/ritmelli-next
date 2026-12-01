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
    by itself; the headphones stay as they are. A new one replaces the one before, and
    zero in either ends it."""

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
