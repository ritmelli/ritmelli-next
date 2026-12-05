from dataclasses import replace

from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.library.ops.analysis_ended import analysis_ended
from ritmelli.features.library.ops.played import played
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.library.tuning import COVER_STEP
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Effect, Outcome, Result, State, on
from ritmelli.ports.clock.effects import Wait, Waited
from ritmelli.sources.effects import FindAlbumTrack, Hit
from ritmelli.storage.effects import FindAudio, SaveShelf


@on(Waited)
def waited(state: State, event: Waited, /) -> Outcome[Result]:
    if event.of.lane == "library.covers":
        return _next_cover(state)
    library, deck = state[LibraryState], state[PlaybackState]
    if event.of.lane == "library.analyze" and library.analyzing is not None:
        return analysis_ended(state, library.analyzing, next_listen=False)
    match deck:
        case PlaybackState(track=Track(ref=ref), status="playing") if (
            ref == library.listen_ref and event.of.lane == "library.listen"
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
        return _analysis_if_due(state.put(counted), record, (SaveShelf(shelf),))
    again = replace(library, shelf=shelf, listen_from=point % lap, listen_left=lap)
    wait = Wait(lap, lane="library.listen")
    return _analysis_if_due(state.put(again), record, (SaveShelf(shelf), wait))


def _analysis_if_due(
    state: State, record: Record, effects: tuple[Effect, ...], /
) -> Outcome[Result]:
    library = state[LibraryState]
    unmeasured = record.tempo is None and record.id not in library.analyzed
    free = (
        library.analyzing is None
        and state[AutoplayState].analyzing is None
        and state[TransitionState].stage != "planning"
    )
    if not (unmeasured and free):
        return Outcome(state, effects=effects)
    find = FindAudio(record.id, lane="library.analyze")
    asked = replace(library, analyzing=record.id)
    return Outcome(state.put(asked), effects=(*effects, find))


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
