from dataclasses import replace

from ritmelli.features.autoplay.ops.ask_album_tracks import ask_album_tracks
from ritmelli.features.autoplay.ops.keep_tempo import keep_tempo
from ritmelli.features.autoplay.ops.order_by_tempo import order_by_tempo
from ritmelli.features.library.ops.analysis_ended import analysis_ended
from ritmelli.features.library.state import LibraryState, Record, Tempo
from ritmelli.features.queue.ops.spread_tempo import spread_tempo
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.analysis.effects import TrackAnalyzed
from ritmelli.storage.effects import SaveShelf


def _measured(record: Record, event: TrackAnalyzed, /) -> Record:
    lufs = record.lufs if event.lufs is None else event.lufs
    return replace(record, lufs=lufs, tempo=Tempo(event.start_bpm, event.end_bpm))


def _left_the_shelf(ended: Outcome[Result], event: TrackAnalyzed, /) -> Outcome[Result]:
    video = f"youtube:{event.of.record}"
    left = keep_tempo(ended.state, video, Tempo(event.start_bpm, event.end_bpm))
    ordered = order_by_tempo(spread_tempo(left.state))
    effects = (*ended.effects, *left.effects)
    events = (*ordered.events, *ask_album_tracks(ordered))
    return Outcome(ordered.state, effects, events)


@on(TrackAnalyzed)
def track_analyzed(state: State, event: TrackAnalyzed, /) -> Outcome[Result]:
    shelf = state[LibraryState].shelf
    ended = analysis_ended(state, event.of.record)
    measured = tuple(
        _measured(each, event) if each.id == event.of.record else each for each in shelf
    )
    if measured == shelf:
        return _left_the_shelf(ended, event)
    kept = ended.state.put(replace(ended.state[LibraryState], shelf=measured))
    effects = (SaveShelf(measured), *ended.effects)
    record = next(each for each in measured if each.id == event.of.record)
    if record.youtube_id is not None:
        done = keep_tempo(kept, f"youtube:{record.youtube_id}", record.tempo)
        kept, effects = done.state, (*effects, *done.effects)
    ordered = order_by_tempo(spread_tempo(kept))
    events = (*ordered.events, *ask_album_tracks(ordered))
    return Outcome(ordered.state, effects, events)
