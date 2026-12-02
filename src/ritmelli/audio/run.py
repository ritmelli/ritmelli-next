from base64 import b64encode
from dataclasses import replace
from itertools import count
from typing import Protocol

import numpy as np
from numpy.typing import NDArray

from ritmelli.audio.core.meters import Laps, Meter
from ritmelli.audio.effects import (
    DeckFailed,
    DeckStarted,
    DrawWaveform,
    FileReleased,
    FilterReaderBack,
    FilterReaderLost,
    LoadDeck,
    MicRateChanged,
    MuteVoice,
    SendVoicePreset,
    SetMusicGain,
    SetVoiceMonitor,
    SetVoiceMonitorGain,
    StopDeck,
    VoicePresetTaken,
    WaveformDrawn,
    WaveformFailed,
)
from ritmelli.audio.feeder import Feed
from ritmelli.audio.messages import (
    AudioCommand,
    AudioEvent,
    CutVoice,
    Failed,
    Load,
    MicRate,
    MonitorVoice,
    MusicGain,
    Preset,
    PresetTaken,
    ReadersChanged,
    Released,
    Started,
    Unload,
)
from ritmelli.audio.waveform import Done
from ritmelli.kernel import Emit, runs


class Controls(Protocol):
    @property
    def laps(self) -> Laps: ...

    def send(self, command: AudioCommand) -> None: ...

    def feed(self, feed: Feed) -> None: ...

    def halt(self) -> None: ...

    def meter(self) -> Meter | None: ...

    def waveform(self, stream: str, done: Done) -> None: ...


class Attached:
    def __init__(self, sound: Controls, post: Emit) -> None:
        self.sound = sound
        self.post = post
        self.tokens = count(1)
        self.generations = count(1)
        self.loads: dict[int, LoadDeck] = {}
        self.monitor_voice = MonitorVoice(on=False, level=0.0)
        self.presets: dict[int, SendVoicePreset] = {}
        self.readers = 0


_attached: Attached | None = None


def attach(sound: Controls, post: Emit) -> None:
    global _attached
    _attached = Attached(sound, post)


def _sound() -> Attached:
    if _attached is None:
        raise RuntimeError("the sound is not started")
    return _attached


def meter() -> Meter | None:
    return None if _attached is None else _attached.sound.meter()


def laps() -> Laps | None:
    return None if _attached is None else _attached.sound.laps


def on_event(event: AudioEvent) -> None:
    attached = _sound()
    match event:
        case Started() if (load := attached.loads.get(event.token)) is not None:
            attached.post(DeckStarted(load, event.frame, event.seconds))
        case Failed() if (load := attached.loads.get(event.token)) is not None:
            attached.post(DeckFailed(load, event.reason))
        case PresetTaken() if (sent := attached.presets.get(event.token)) is not None:
            attached.post(VoicePresetTaken(sent, event.error))
        case MicRate():
            attached.post(MicRateChanged(event.hz))
        case ReadersChanged():
            before, attached.readers = attached.readers, event.count
            if bool(before) != bool(event.count):
                attached.post(FilterReaderBack() if event.count else FilterReaderLost())
        case Released():
            attached.post(FileReleased(event.stream))
        case _:
            pass


@runs(SetMusicGain, rail="sound")
def set_music_gain(effect: SetMusicGain, _emit: Emit, /) -> None:
    _sound().sound.send(MusicGain(effect.level))


@runs(LoadDeck, rail="sound")
def load_deck(effect: LoadDeck, _emit: Emit, /) -> None:
    attached = _sound()
    token, generation = next(attached.tokens), next(attached.generations)
    attached.loads = {token: effect}
    attached.sound.feed(
        Feed(generation, effect.stream, effect.start, measure=False, repeat=False)
    )
    attached.sound.send(Load(token, 0, generation, effect.start))


@runs(StopDeck, rail="sound")
def stop_deck(_effect: StopDeck, _emit: Emit, /) -> None:
    attached = _sound()
    attached.loads = {}
    attached.sound.halt()
    attached.sound.send(Unload(next(attached.tokens), 0))


@runs(SendVoicePreset, rail="sound")
def send_voice_preset(effect: SendVoicePreset, _emit: Emit, /) -> None:
    attached = _sound()
    token = next(attached.tokens)
    attached.presets = {token: effect}
    attached.sound.send(Preset(token, effect.data))


@runs(DrawWaveform, rail="general")
def draw_waveform(effect: DrawWaveform, emit: Emit, /) -> None:
    def done(columns: NDArray[np.uint8] | None, reason: str) -> None:
        if columns is None:
            emit(WaveformFailed(effect, reason))
        else:
            emit(WaveformDrawn(effect, b64encode(columns.tobytes()).decode("ascii")))

    _sound().sound.waveform(effect.stream, done)


@runs(MuteVoice, rail="sound")
def mute_voice(effect: MuteVoice, _emit: Emit, /) -> None:
    _sound().sound.send(CutVoice(effect.on))


@runs(SetVoiceMonitor, rail="sound")
def set_voice_monitor(effect: SetVoiceMonitor, _emit: Emit, /) -> None:
    attached = _sound()
    attached.monitor_voice = replace(attached.monitor_voice, on=effect.on)
    attached.sound.send(attached.monitor_voice)


@runs(SetVoiceMonitorGain, rail="sound")
def set_voice_monitor_gain(gain: SetVoiceMonitorGain, _emit: Emit, /) -> None:
    attached = _sound()
    attached.monitor_voice = replace(attached.monitor_voice, level=gain.level)
    attached.sound.send(attached.monitor_voice)
