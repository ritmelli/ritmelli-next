from ritmelli.kernel import Emit, runs
from ritmelli.sources.effects import (
    Hit,
    Resolve,
    Resolved,
    ResolveFailed,
    SearchFailed,
    SearchTracks,
    TracksFound,
)

TRACKS = tuple(
    Hit(f"mock:{title.lower()}", title, 180.0, "Mock", None)
    for title in ("One", "Two", "Three", "Four", "Five")
)


@runs(Resolve, rail="sources")
def resolve(effect: Resolve, emit: Emit, /) -> None:
    if effect.ref == "mock:refuse":
        emit(ResolveFailed(effect, "mock refused"))
    else:
        emit(Resolved(effect, f"memory:{effect.ref}"))


@runs(SearchTracks, rail="sources")
def search_tracks(effect: SearchTracks, emit: Emit, /) -> None:
    if effect.text == "mock:fail":
        emit(SearchFailed(effect, "mock failed"))
    else:
        text = effect.text.casefold()
        found = tuple(hit for hit in TRACKS if text in hit.title.casefold())
        emit(TracksFound(effect, found[effect.start : effect.start + effect.count]))
