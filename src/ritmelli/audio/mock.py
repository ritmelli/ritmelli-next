from ritmelli.audio.effects import (
    DeckFailed,
    DeckStarted,
    DrawWaveform,
    LoadDeck,
    SendVoicePreset,
    SetMusicGain,
    StopDeck,
    VoicePresetTaken,
    WaveformDrawn,
    WaveformFailed,
)
from ritmelli.kernel import Emit, runs

gains: dict[str, float] = {}
stops: list[StopDeck] = []


@runs(SetMusicGain, rail="sound")
def set_music_gain(effect: SetMusicGain, _emit: Emit, /) -> None:
    gains["music"] = effect.level


@runs(LoadDeck, rail="sound")
def load_deck(effect: LoadDeck, emit: Emit, /) -> None:
    if effect.stream.endswith(":broken"):
        emit(DeckFailed(effect, "mock stream broken"))
    else:
        emit(DeckStarted(effect, 0))


@runs(StopDeck, rail="sound")
def stop_deck(effect: StopDeck, _emit: Emit, /) -> None:
    stops.append(effect)


@runs(SendVoicePreset, rail="sound")
def send_voice_preset(effect: SendVoicePreset, emit: Emit, /) -> None:
    emit(VoicePresetTaken(effect, 0))


@runs(DrawWaveform, rail="general")
def draw_waveform(effect: DrawWaveform, emit: Emit, /) -> None:
    if effect.stream.endswith(":broken"):
        emit(WaveformFailed(effect, "mock stream broken"))
    else:
        emit(WaveformDrawn(effect, ""))
