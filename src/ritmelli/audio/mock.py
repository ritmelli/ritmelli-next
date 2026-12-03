from ritmelli.audio.effects import (
    DeckEnded,
    DeckFailed,
    DeckMarked,
    DeckMoved,
    DeckPaused,
    DeckResumed,
    DeckStarted,
    DrawWaveform,
    DuckMusic,
    LoadDeck,
    MarkDeck,
    MuteVoice,
    PauseDeck,
    PlayQuickSound,
    PositionRead,
    QuickSoundEnded,
    ReadPosition,
    RepeatDeck,
    ResumeDeck,
    SeekDeck,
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
repeats: list[RepeatDeck] = []
sent: list[Effect] = []


@runs(SetMusicGain, rail="sound")
def set_music_gain(effect: SetMusicGain, _emit: Emit, /) -> None:
    gains["music"] = effect.level


@runs(LoadDeck, rail="sound")
def load_deck(effect: LoadDeck, emit: Emit, /) -> None:
    if effect.stream.endswith(":broken"):
        emit(DeckFailed(effect, "mock stream broken"))
    else:
        emit(DeckStarted(effect, 0, effect.start))
        if effect.stream.endswith(":ends") and not effect.repeat:
            emit(DeckEnded(effect, 0, effect.start))


@runs(StopDeck, rail="sound")
def stop_deck(effect: StopDeck, _emit: Emit, /) -> None:
    stops.append(effect)


@runs(PauseDeck, rail="sound")
def pause_deck(effect: PauseDeck, emit: Emit, /) -> None:
    emit(DeckPaused(effect, 0, 0.0))


@runs(ResumeDeck, rail="sound")
def resume_deck(effect: ResumeDeck, emit: Emit, /) -> None:
    emit(DeckResumed(effect, 0, 0.0))


@runs(SeekDeck, rail="sound")
def seek_deck(effect: SeekDeck, emit: Emit, /) -> None:
    emit(DeckMoved(effect, 0, effect.seconds))


@runs(MarkDeck, rail="sound")
def mark_deck(effect: MarkDeck, emit: Emit, /) -> None:
    emit(DeckMarked(effect, 0))


@runs(ReadPosition, rail="sound")
def read_position(effect: ReadPosition, emit: Emit, /) -> None:
    emit(PositionRead(effect, 0.0))


@runs(RepeatDeck, rail="sound")
def repeat_deck(effect: RepeatDeck, _emit: Emit, /) -> None:
    repeats.append(effect)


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
