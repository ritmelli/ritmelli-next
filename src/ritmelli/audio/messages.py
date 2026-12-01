"""What crosses into the sound thread and out of it, and how. Seven ways:

1. Keeper to sound: commands, ready and serializable data, in a queue with no lock,
   with the keeper as its one producer.
2. Sound to keeper: events, in a queue with no lock that the pump empties 15 times a
   second. The sound thread never wakes another thread.
3. Sound to screens: the meter, a last value that may be lost. It is not state.
4. Feeder to sound: decoded audio, copied into blocks the deck allocated once and kept
   by their number. The feeder never hands over an array of its own.
5. Sound to headphones: a short queue that the thread of the device takes from.
6. Fallback microphone to sound: the voice, pushed by the thread of the device when the
   microphone has no filter.
7. The open input stream: nothing is read from it while the filter lives. It keeps the
   filter and the ring alive with the game closed; closing it takes the ring down.
"""

from dataclasses import dataclass

RATE = 48000
BLOCK = 480
CHANNELS = 2


@dataclass(frozen=True)
class AudioEvent:
    pass


@dataclass(frozen=True)
class DryOut(AudioEvent):
    at: float
    lap_ms: float
    state: str
    readers: int
    level_db: float


@dataclass(frozen=True)
class ReadersChanged(AudioEvent):
    count: int


@dataclass(frozen=True)
class RingFailed(AudioEvent):
    reason: str
