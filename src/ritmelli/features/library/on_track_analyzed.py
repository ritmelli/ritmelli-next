from dataclasses import replace

from ritmelli.features.autoplay.ops.order_by_tempo import order_by_tempo
from ritmelli.features.library.ops.analysis_ended import analysis_ended
from ritmelli.features.library.state import LibraryState, Record, Tempo
from ritmelli.features.queue.ops.next_changed import next_changed
from ritmelli.features.queue.ops.spread_tempo import spread_tempo
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.analysis.effects import TrackAnalyzed
from ritmelli.storage.effects import SaveShelf


def _measured(record: Record, event: TrackAnalyzed, /) -> Record:
    lufs = record.lufs if event.lufs is None else event.lufs
    return replace(record, lufs=lufs, tempo=Tempo(event.start_bpm, event.end_bpm))


@on(TrackAnalyzed)
def track_analyzed(state: State, event: TrackAnalyzed, /) -> Outcome[Result]:
    shelf = state[LibraryState].shelf
    ended = analysis_ended(state, event.of.record)
    measured = tuple(
        _measured(each, event) if each.id == event.of.record else each for each in shelf
    )
    if measured == shelf:
        return ended
    kept = ended.state.put(replace(ended.state[LibraryState], shelf=measured))
    ordered = order_by_tempo(spread_tempo(kept))
    changed = next_changed(state, ordered)
    effects = (SaveShelf(measured), *ended.effects)
    return Outcome(ordered, effects=effects, events=changed)
