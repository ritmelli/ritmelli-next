from ritmelli.features.autoplay.ops.measured_and_ordered import measured_and_ordered
from ritmelli.features.library.state import Tempo
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.analysis.effects import TrackAnalyzed


@on(TrackAnalyzed)
def track_analyzed(state: State, event: TrackAnalyzed, /) -> Outcome[Result]:
    tempo = Tempo(event.start_bpm, event.end_bpm)
    return measured_and_ordered(state, event.of.record, tempo)
