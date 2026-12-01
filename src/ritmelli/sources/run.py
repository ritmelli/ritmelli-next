from ritmelli.kernel import Constant, Emit, runs
from ritmelli.sources import children
from ritmelli.sources.children import SourceFailed
from ritmelli.sources.effects import (
    Resolve,
    Resolved,
    ResolveFailed,
    SearchFailed,
    SearchTracks,
    TracksFound,
    WarmSources,
)

RESOLVE_TIMEOUT = Constant(
    15, "s", why="A skip waits 20 s, and shows why it failed only if this ends first."
)
SEARCH_TIMEOUT = Constant(
    25, "s", why="A search waits 30 s, and shows why it failed only if this ends first."
)


@runs(Resolve, rail="sources")
def resolve(effect: Resolve, emit: Emit, /) -> None:
    try:
        name, target = children.split(effect.ref)
        found = children.ask(name, {"op": "resolve", "target": target}, RESOLVE_TIMEOUT)
    except SourceFailed as error:
        emit(ResolveFailed(effect, str(error)))
    else:
        emit(Resolved(effect, found["stream"]))


@runs(SearchTracks, rail="sources")
def search_tracks(effect: SearchTracks, emit: Emit, /) -> None:
    asked = {
        "op": "search",
        "text": effect.text,
        "count": effect.count,
        "start": effect.start,
    }
    try:
        found = children.ask("youtube", asked, SEARCH_TIMEOUT)
    except SourceFailed as error:
        emit(SearchFailed(effect, str(error)))
    else:
        emit(TracksFound(effect, tuple(map(children.hit, found))))


@runs(WarmSources, rail="sources")
def warm_sources(_effect: WarmSources, _emit: Emit, /) -> None:
    children.warm("youtube")
