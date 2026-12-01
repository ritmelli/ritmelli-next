from ritmelli.audio.effects import (
    DeckFailed,
    DeckStarted,
    DrawWaveform,
    DuckMusic,
    LoadDeck,
    MuteVoice,
    PlayQuickSound,
    QuickSoundEnded,
    SendTestTone,
    SendVoicePreset,
    SetAutoLevel,
    SetMonitor,
    SetMonitorGain,
    SetMusicGain,
    SetVoiceMonitor,
    SetVoiceMonitorGain,
    SilenceQuickSounds,
    StopDeck,
    VoicePresetTaken,
    WaveformDrawn,
    WaveformFailed,
)
from ritmelli.kernel import Effect, Emit, runs

gains: dict[str, float] = {}
stops: list[StopDeck] = []
sent: list[Effect] = []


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


@runs(PlayQuickSound, rail="sound")
def play_quick_sound(effect: PlayQuickSound, emit: Emit, /) -> None:
    sent.append(effect)
    if effect.stream.endswith(":ends"):
        emit(QuickSoundEnded(effect))


@runs(SilenceQuickSounds, rail="sound")
def silence_quick_sounds(effect: SilenceQuickSounds, _emit: Emit, /) -> None:
    sent.append(effect)


@runs(DuckMusic, rail="sound")
def duck_music(effect: DuckMusic, _emit: Emit, /) -> None:
    sent.append(effect)


@runs(SendTestTone, rail="sound")
def send_test_tone(effect: SendTestTone, _emit: Emit, /) -> None:
    sent.append(effect)


@runs(SetMonitor, rail="sound")
def set_monitor(effect: SetMonitor, _emit: Emit, /) -> None:
    sent.append(effect)


@runs(SetMonitorGain, rail="sound")
def set_monitor_gain(effect: SetMonitorGain, _emit: Emit, /) -> None:
    sent.append(effect)


@runs(SetAutoLevel, rail="sound")
def set_auto_level(effect: SetAutoLevel, _emit: Emit, /) -> None:
    sent.append(effect)


@runs(MuteVoice, rail="sound")
def mute_voice(effect: MuteVoice, _emit: Emit, /) -> None:
    sent.append(effect)


@runs(SetVoiceMonitor, rail="sound")
def set_voice_monitor(effect: SetVoiceMonitor, _emit: Emit, /) -> None:
    sent.append(effect)


@runs(SetVoiceMonitorGain, rail="sound")
def set_voice_monitor_gain(effect: SetVoiceMonitorGain, _emit: Emit, /) -> None:
    sent.append(effect)
