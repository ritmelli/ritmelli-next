from ritmelli.kernel import Emit, runs
from ritmelli.ports.http.effects import Post, Posted


@runs(Post, rail="general")
def post(effect: Post, emit: Emit, /) -> None:
    emit(Posted(effect, 204))
