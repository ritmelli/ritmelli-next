from dataclasses import replace

from ritmelli.features.library.ops.played import played
from ritmelli.features.library.state import DeckHeard, LibraryState
from ritmelli.kernel import Constant, Outcome, Result, State, on
from ritmelli.ports.clock.effects import Wait

LISTEN = Constant(30.0, "s", why="Playing this long counts a listen, as in v0.7.0.")
SHORT = Constant(
    0.8, "ratio", why="A short record counts once this part of it played, as in v0.7.0."
)


@on(DeckHeard)
def deck_heard(state: State, event: DeckHeard, /) -> Outcome[Result]:
    library = state[LibraryState]
    left = library.listen_left
    if event.ref != library.listen_ref or event.seconds < library.listen_from:
        record = played(state, event.ref)
        duration = record.duration if record is not None else None
        left = min(LISTEN, duration * SHORT) if duration else LISTEN
    elif not event.playing:
        left -= event.seconds - library.listen_from
    heard = replace(
        library, listen_ref=event.ref, listen_from=event.seconds, listen_left=left
    )
    wait = (Wait(left, lane="library.listen"),) if event.playing and left > 0 else ()
    return Outcome(state.put(heard), effects=wait)
