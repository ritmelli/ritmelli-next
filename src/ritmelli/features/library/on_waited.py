from dataclasses import replace

from ritmelli.features.library.ops.played import played
from ritmelli.features.library.state import LibraryState
from ritmelli.features.library.tuning import COVER_STEP
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.clock.effects import Wait, Waited
from ritmelli.sources.effects import FindAlbumTrack, Hit
from ritmelli.storage.effects import SaveShelf


@on(Waited)
def waited(state: State, event: Waited, /) -> Outcome[Result]:
    if event.of.lane == "library.covers":
        return _next_cover(state)
    library, deck = state[LibraryState], state[PlaybackState]
    match deck:
        case PlaybackState(track=Track(ref=ref), status="playing") if (
            ref == library.listen_ref
        ):
            record = played(state, ref)
        case _:
            record = None
    if record is None:
        return Outcome(state)
    shelf = tuple(
        replace(each, plays=each.plays + 1) if each is record else each
        for each in library.shelf
    )
    point = library.listen_from + library.listen_left
    lap = record.duration
    if not lap:
        counted = replace(library, shelf=shelf, listen_from=point, listen_left=0.0)
        return Outcome(state.put(counted), effects=(SaveShelf(shelf),))
    again = replace(library, shelf=shelf, listen_from=point % lap, listen_left=lap)
    wait = Wait(lap, lane="library.listen")
    return Outcome(state.put(again), effects=(SaveShelf(shelf), wait))


def _next_cover(state: State, /) -> Outcome[Result]:
    record = next(
        (
            each
            for each in state[LibraryState].shelf
            if not each.cover_looked_up and each.duration and each.youtube_id
        ),
        None,
    )
    if record is None:
        return Outcome(state, effects=(Wait(COVER_STEP, lane="library.covers"),))
    ref = f"youtube:{record.youtube_id}"
    hit = Hit(ref, record.title, record.duration, record.channel, record.thumb)
    return Outcome(state, effects=(FindAlbumTrack(hit, None),))
