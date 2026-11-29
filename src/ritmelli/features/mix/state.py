from dataclasses import dataclass

from ritmelli.kernel import Constant, Role, shown, slice_

FIRST_VOLUME = Constant(0.6, "level", why="The volume of a new install, as in v0.7.0.")


@slice_
@dataclass(frozen=True)
class MixState:
    volume: float = shown(FIRST_VOLUME, to={Role.PHONE, Role.REMOTE})
