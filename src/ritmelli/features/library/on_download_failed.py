from dataclasses import replace

from ritmelli.audio.effects import StopDeck
from ritmelli.features.library.state import LibraryState
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.ops.play_failed import play_failed
from ritmelli.kernel import Outcome, Result, State, message, on
from ritmelli.sources.effects import DownloadFailed


@on(DownloadFailed)
def download_failed(state: State, event: DownloadFailed, /) -> Outcome[Result]:
    library = state[LibraryState]
    said = message(__name__, "download.failed", detail=event.reason)
    downloads = tuple(
        replace(each, status="error", error=said) if each.id == event.of.job else each
        for each in library.downloads
    )
    state = state.put(replace(library, downloads=downloads))
    match state[PlaybackState]:
        case PlaybackState(track=Track(ref), status="loading") if ref == event.of.ref:
            stopped = play_failed(state, "queue.play_failed", detail=event.reason).state
            return Outcome(stopped, effects=(StopDeck(lane="deck.load"),))
        case _:
            return Outcome(state)
