from ritmelli.audio.effects import (
    DeckFailed,
    DeckStarted,
    LoadDeck,
    SetMusicGain,
    StopDeck,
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
