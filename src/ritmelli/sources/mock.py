from ritmelli.kernel import Emit, runs
from ritmelli.sources.effects import Resolve, Resolved, ResolveFailed


@runs(Resolve, rail="sources")
def resolve(effect: Resolve, emit: Emit, /) -> None:
    if effect.ref == "mock:refuse":
        emit(ResolveFailed(effect, "mock refused"))
    else:
        emit(Resolved(effect, f"memory:{effect.ref}"))
