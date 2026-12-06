from dataclasses import replace

from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.kernel import State


def tempo_to_video(state: State, video: str, tempo: Tempo, /) -> State:
    autoplay = state[AutoplayState]
    others = (each for each in autoplay.analyzed if each.ref != video)
    analyzed = (*others, VideoTempo(video, tempo))
    return state.put(replace(autoplay, analyzed=analyzed))
