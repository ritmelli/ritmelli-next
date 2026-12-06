from dataclasses import replace

from ritmelli.features.autoplay.ops.measured import measured
from ritmelli.features.autoplay.ops.order_by_tempo import order_with_next_hour
from ritmelli.features.library.state import Tempo
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.analysis.effects import TrackAnalyzed


@on(TrackAnalyzed)
def track_analyzed(state: State, event: TrackAnalyzed, /) -> Outcome[Result]:
    tempo = Tempo(event.start_bpm, event.end_bpm)
    done = measured(state, event.of.record, tempo)
    ordered = order_with_next_hour(done.state)
    events = (*done.events, *ordered.events)
    return replace(ordered, effects=(*done.effects, *ordered.effects), events=events)
