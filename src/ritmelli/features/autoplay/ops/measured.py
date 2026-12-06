from dataclasses import replace

from ritmelli.features.autoplay.ops.ask_tempo import ask_tempo
from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.autoplay.tuning import FAILED_AGAIN_AFTER
from ritmelli.features.library.state import Tempo
from ritmelli.features.queue.ops.spread_tempo import spread_tempo
from ritmelli.kernel import Outcome, Result, State
from ritmelli.ports.clock.effects import Wait


def measured(state: State, video: str, tempo: Tempo | None, /) -> Outcome[Result]:
    autoplay = state[AutoplayState]
    analyzing = autoplay.analyzing or video
    kept = (analyzing,) if tempo is None else dict.fromkeys((analyzing, video))
    analyzed = (*autoplay.analyzed, *(VideoTempo(each, tempo) for each in kept))
    asked = ask_tempo(spread_tempo(state.put(replace(autoplay, analyzed=analyzed))))
    if tempo is not None:
        return asked
    again = Wait(FAILED_AGAIN_AFTER, lane=f"autoplay.failed:{analyzing}")
    return replace(asked, effects=(*asked.effects, again))
