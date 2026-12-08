from dataclasses import dataclass, replace

from ritmelli.audio.effects import PauseDeck
from ritmelli.features.library.state import DeckHeard
from ritmelli.features.playback.ops.anchored import anchored
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.transition.state import DeckChanged
from ritmelli.kernel import Outcome, Result, State


@dataclass(frozen=True)
class NowPlaying(Result):
    ref: str
    title: str


def started(state: State, frame: int, seconds: float, /) -> Outcome[NowPlaying]:
    deck = state[PlaybackState]
    track = deck.track
    if track is None:
        return Outcome(state)
    held = deck.status == "paused"
    deck = replace(
        deck,
        status="paused" if held else "playing",
        starting=False,
        load_sent=False,
    )
    now = NowPlaying(track.ref, track.title)
    pause = (PauseDeck(),) if held else ()
    heard = () if held else (DeckHeard(track.ref, seconds, True),)
    playing = anchored(state.put(deck), frame, seconds)
    events = (*heard, DeckChanged(moved=True))
    return Outcome(playing, effects=pause, events=events, result=now)
