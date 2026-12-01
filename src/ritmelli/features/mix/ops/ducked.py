from dataclasses import replace

from ritmelli.features.mix.state import Duck, MixState
from ritmelli.kernel import State


def ducked(state: State, db: float, ms: int, /) -> State:
    duck = Duck(db, ms) if db > 0 and ms > 0 else None
    return state.put(replace(state[MixState], ducked=duck))
