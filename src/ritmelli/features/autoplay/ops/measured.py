from dataclasses import replace

from ritmelli.features.autoplay.ops.ask_tempo import ask_tempo
from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.kernel import Outcome, Result, State


def measured(state: State, video: str, tempo: Tempo | None, /) -> Outcome[Result]:
    autoplay = state[AutoplayState]
    analyzed = (*autoplay.analyzed, VideoTempo(video, tempo))
    return ask_tempo(state.put(replace(autoplay, analyzed=analyzed)))
