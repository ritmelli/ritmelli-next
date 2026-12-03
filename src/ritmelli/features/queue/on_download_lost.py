from ritmelli.audio.effects import StopDeck
from ritmelli.features.playback.ops.errored import errored
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.ops.stream_failed import stream_failed
from ritmelli.features.queue.state import DownloadLost
from ritmelli.kernel import Outcome, Result, State, on


@on(DownloadLost)
def download_lost(state: State, event: DownloadLost, /) -> Outcome[Result]:
    match state[PlaybackState]:
        case PlaybackState(track=Track(ref), status="loading") if ref == event.ref:
            failed = stream_failed(errored(state, None), event.reason, None)
            stop = StopDeck(lane="deck.load")
            return Outcome(failed.state, effects=(stop, *failed.effects))
        case _:
            return Outcome(state)
