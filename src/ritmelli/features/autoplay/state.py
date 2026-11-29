from dataclasses import dataclass

from ritmelli.kernel import Role, shown, slice_


@slice_
@dataclass(frozen=True)
class AutoplayState:
    on: bool = shown(True, to={Role.PHONE})
    refused: tuple[str, ...] = ()
