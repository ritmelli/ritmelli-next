from dataclasses import replace

from ritmelli.audio.effects import DeckStarted
from ritmelli.features.autoplay.state import SimilarAsked
from ritmelli.features.playback.ops.started import NowPlaying, started
from ritmelli.kernel import Outcome, State, on


@on(DeckStarted)
def deck_started(state: State, event: DeckStarted, /) -> Outcome[NowPlaying]:
    done = started(state, event.frame, event.seconds)
    asked = SimilarAsked(new_track=True, video=event.of.tag)
    return replace(done, events=(*done.events, asked))
