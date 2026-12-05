from dataclasses import replace

from ritmelli.features.autoplay.ops.ask_tempo import ask_tempo
from ritmelli.features.autoplay.ops.keep_tempo import keep_tempo
from ritmelli.features.library.state import Tempo
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.analysis.effects import TrackAnalyzed


@on(TrackAnalyzed)
def track_analyzed(state: State, event: TrackAnalyzed, /) -> Outcome[Result]:
    tempo = Tempo(event.start_bpm, event.end_bpm)
    kept = keep_tempo(state, event.of.record, tempo)
    done = ask_tempo(kept.state)
    return replace(done, effects=(*kept.effects, *done.effects))
