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
