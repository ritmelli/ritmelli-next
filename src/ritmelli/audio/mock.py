from ritmelli.audio.effects import (
    DeckEnded,
    DeckFailed,
    DeckMoved,
    DeckPaused,
    DeckResumed,
    DeckStarted,
    LoadDeck,
    PauseDeck,
    PositionRead,
    ReadPosition,
    RepeatDeck,
    ResumeDeck,
    SeekDeck,
    SetMusicGain,
    StopDeck,
)
from ritmelli.kernel import Emit, runs

gains: dict[str, float] = {}
stops: list[StopDeck] = []
repeats: list[RepeatDeck] = []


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


@runs(ReadPosition, rail="sound")
def read_position(effect: ReadPosition, emit: Emit, /) -> None:
    emit(PositionRead(effect, 0.0))


@runs(RepeatDeck, rail="sound")
def repeat_deck(effect: RepeatDeck, _emit: Emit, /) -> None:
    repeats.append(effect)
