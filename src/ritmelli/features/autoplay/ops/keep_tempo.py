from dataclasses import replace

from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.kernel import Outcome, Result, State
from ritmelli.storage.effects import SaveTempos


def keep_tempo(state: State, video: str, tempo: Tempo | None, /) -> Outcome[Result]:
    autoplay = state[AutoplayState]
    others = (each for each in autoplay.analyzed if each.ref != video)
    analyzed = (*others, VideoTempo(video, tempo))
    saved = SaveTempos(tuple(each for each in analyzed if each.tempo is not None))
    return Outcome(state.put(replace(autoplay, analyzed=analyzed)), effects=(saved,))
