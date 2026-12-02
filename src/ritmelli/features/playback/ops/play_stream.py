from ritmelli.audio.effects import LoadDeck
from ritmelli.features.library.ops.loaded import loaded
from ritmelli.features.playback.ops.started import NowPlaying
from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import Resolved
from ritmelli.storage.effects import AudioFound


def play_stream(state: State, found: Resolved | AudioFound, /) -> Outcome[NowPlaying]:
    deck, record = state[PlaybackState], loaded(state)
    start = 0.0 if deck.anchor is None else deck.anchor.seconds
    lufs = None if record is None else record.lufs
    load_deck = LoadDeck(found.stream, start, deck.repeat, lufs, lane="deck.load")
    return Outcome(state, reply_on=load_deck)
