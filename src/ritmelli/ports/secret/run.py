import secrets
from datetime import UTC, datetime

from ritmelli.kernel import Emit, runs
from ritmelli.ports.secret.effects import Draw, Drawn


@runs(Draw, rail="general")
def draw(effect: Draw, emit: Emit, /) -> None:
    if effect.kind == "code":
        value = f"{secrets.randbelow(10**6):06d}"
    else:
        value = secrets.token_urlsafe(32)
    emit(Drawn(effect, value, datetime.now(UTC).isoformat(timespec="seconds")))
