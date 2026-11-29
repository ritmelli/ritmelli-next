from ritmelli.audio.effects import DeckFailed, DeckStarted, LoadDeck, SetMusicGain
from ritmelli.kernel import Emit, runs

gains: dict[str, float] = {}


@runs(SetMusicGain, rail="sound")
def set_music_gain(effect: SetMusicGain, _emit: Emit, /) -> None:
    gains["music"] = effect.level


@runs(LoadDeck, rail="sound")
def load_deck(effect: LoadDeck, emit: Emit, /) -> None:
    if effect.stream.endswith(":broken"):
        emit(DeckFailed(effect, "mock stream broken"))
    else:
        emit(DeckStarted(effect, 0))
