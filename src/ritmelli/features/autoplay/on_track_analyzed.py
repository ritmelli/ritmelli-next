from dataclasses import replace

from ritmelli.features.autoplay.ops.measured import measured
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.library.state import Tempo
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.analysis.effects import TrackAnalyzed
from ritmelli.storage.effects import SaveTempos


@on(TrackAnalyzed)
def track_analyzed(state: State, event: TrackAnalyzed, /) -> Outcome[Result]:
    tempo = Tempo(event.start_bpm, event.end_bpm)
    done = measured(state, event.of.record, tempo)
    analyzed = done.state[AutoplayState].analyzed
    saved = SaveTempos(tuple(each for each in analyzed if each.tempo is not None))
    return replace(done, effects=(saved, *done.effects))
