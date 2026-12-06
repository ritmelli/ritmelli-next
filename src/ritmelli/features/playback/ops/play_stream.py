from ritmelli.audio.effects import LoadDeck
from ritmelli.features.library.ops.lufs_of import lufs_of
from ritmelli.features.playback.ops.started import NowPlaying
from ritmelli.features.playback.state import PlaybackState
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import Resolved
from ritmelli.storage.effects import AudioFound


def play_stream(state: State, found: Resolved | AudioFound, /) -> Outcome[NowPlaying]:
    deck = state[PlaybackState]
    start = 0.0 if deck.anchor is None else deck.anchor.seconds
    lufs = None if deck.track is None else lufs_of(state, deck.track.ref)
    load_deck = LoadDeck(found.stream, start, deck.repeat, lufs, lane="deck.load")
    return Outcome(state, reply_on=load_deck)
