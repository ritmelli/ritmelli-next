from itertools import count

from ritmelli.kernel import Emit, runs
from ritmelli.ports.secret.effects import Draw, Drawn

keys = count(1)


@runs(Draw, rail="general")
def draw(effect: Draw, emit: Emit, /) -> None:
    value = "123456" if effect.kind == "code" else f"mock-key-{next(keys)}"
    emit(Drawn(effect, value, "2026-01-01T00:00:00+00:00"))
