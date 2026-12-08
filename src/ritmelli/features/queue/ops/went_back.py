from dataclasses import dataclass

from ritmelli.features.playback.ops.load import load
from ritmelli.features.playback.ops.rewound import rewound
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.ops.back import back
from ritmelli.features.queue.ops.deleted import deleted
from ritmelli.features.queue.ops.numbered import numbered
from ritmelli.features.queue.ops.place import place
from ritmelli.features.queue.state import Entry
from ritmelli.features.transition.state import DeckChanged
from ritmelli.kernel import Outcome, Result, State


@dataclass(frozen=True)
class WentBack(Result):
    did: str


def went_back(state: State, restart: bool, /) -> Outcome[WentBack]:
    last = None if restart else back(state)
    if last is None:
        state, seek = rewound(state)
        return Outcome(state, effects=(seek,), result=WentBack("start"))
    state, track = last
    leaving = state[PlaybackState].track
    if leaving is not None and not deleted(state, leaving.ref):
        entry = Entry(
            "",
            leaving.ref,
            leaving.title,
            leaving.duration,
            leaving.channel,
            leaving.thumb,
            similar=leaving.similar,
            tempo=leaving.tempo,
            video=leaving.video,
            seed_title=leaving.seed_title,
        )
        state, entry = numbered(state, entry)
        state, _ = place(state, entry, True)
    state, resolve = load(state, track, 0.0, False)
    return Outcome(
        state,
        effects=(resolve,),
        events=(DeckChanged(moved=True),),
        result=WentBack("previous"),
    )
