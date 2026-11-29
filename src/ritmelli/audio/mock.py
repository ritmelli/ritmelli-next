from ritmelli.audio.effects import DeckFailed, DeckStarted, LoadDeck
from ritmelli.kernel import Emit, runs


@runs(LoadDeck, rail="sound")
def load_deck(effect: LoadDeck, emit: Emit, /) -> None:
    if effect.stream.endswith(":broken"):
        emit(DeckFailed(effect, "mock stream broken"))
    else:
        emit(DeckStarted(effect, 0))
