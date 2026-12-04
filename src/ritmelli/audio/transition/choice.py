from typing import NamedTuple

from ritmelli.audio.transition.ending import Ending
from ritmelli.audio.transition.tuning import FADE_MIN_S, HARD_OVERLAP_S, OVERLAP_MAX_S


class Choice(NamedTuple):
    end: float
    fall: float
    fade: bool
    cross: float
    overlap: float


def choice(ending: Ending, position: float) -> Choice:
    fall = ending.low - ending.drop
    overlap = min(fall, OVERLAP_MAX_S)
    if fall >= FADE_MIN_S and ending.low - overlap >= position:
        return Choice(ending.end, fall, True, ending.low - overlap, overlap)
    return Choice(ending.end, fall, False, ending.end - HARD_OVERLAP_S, HARD_OVERLAP_S)
