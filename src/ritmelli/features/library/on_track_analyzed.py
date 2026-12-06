from dataclasses import replace

from ritmelli.features.autoplay.ops.keep_tempo import keep_tempo
from ritmelli.features.autoplay.ops.order_by_tempo import order_by_tempo
from ritmelli.features.library.ops.analysis_ended import analysis_ended
from ritmelli.features.library.state import LibraryState, Record, Tempo
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.ops.next_changed import next_changed
from ritmelli.features.queue.ops.retire import VIDEO_KEY
from ritmelli.features.queue.ops.spread_tempo import spread_tempo
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.analysis.effects import TrackAnalyzed
from ritmelli.storage.effects import SaveShelf


def _measured(record: Record, event: TrackAnalyzed, /) -> Record:
    lufs = record.lufs if event.lufs is None else event.lufs
    return replace(record, lufs=lufs, tempo=Tempo(event.start_bpm, event.end_bpm))


def _left_the_shelf(
    state: State, ended: Outcome[Result], event: TrackAnalyzed, /
) -> Outcome[Result]:
    track = ended.state[PlaybackState].track
    on_deck = track is not None and track.ref == f"shelf:{event.of.record}"
    video = f"youtube:{event.of.record}"
    if not on_deck and not VIDEO_KEY.fullmatch(video):
        return ended
    left = keep_tempo(ended.state, video, Tempo(event.start_bpm, event.end_bpm))
    ordered = order_by_tempo(spread_tempo(left.state))
    effects = (*ended.effects, *left.effects)
    return Outcome(ordered, effects=effects, events=next_changed(state, ordered))


@on(TrackAnalyzed)
def track_analyzed(state: State, event: TrackAnalyzed, /) -> Outcome[Result]:
    shelf = state[LibraryState].shelf
    ended = analysis_ended(state, event.of.record)
    measured = tuple(
        _measured(each, event) if each.id == event.of.record else each for each in shelf
    )
    if measured == shelf:
        return _left_the_shelf(state, ended, event)
    kept = ended.state.put(replace(ended.state[LibraryState], shelf=measured))
    effects = (SaveShelf(measured), *ended.effects)
    record = next(each for each in measured if each.id == event.of.record)
    if record.youtube_id is not None:
        done = keep_tempo(kept, f"youtube:{record.youtube_id}", record.tempo)
        kept, effects = done.state, (*effects, *done.effects)
    ordered = order_by_tempo(spread_tempo(kept))
    changed = next_changed(state, ordered)
    return Outcome(ordered, effects=effects, events=changed)
