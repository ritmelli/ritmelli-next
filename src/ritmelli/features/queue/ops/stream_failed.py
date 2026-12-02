from ritmelli.features.library.state import LibraryState
from ritmelli.features.playback.ops.errored import errored
from ritmelli.features.playback.ops.started import NowPlaying
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.ops.play_failed import play_failed
from ritmelli.kernel import Message, Outcome, State


def stream_failed(
    state: State, reason: str, waiting: Message | None, /
) -> Outcome[NowPlaying]:
    downloads = state[LibraryState].downloads
    running = {each.id for each in downloads if each.status == "running"}
    match state[PlaybackState]:
        case PlaybackState(track=Track(ref, title), status="loading") if ref in running:
            return Outcome(errored(state, waiting), result=NowPlaying(ref, title))
        case _:
            return play_failed(state, "queue.play_failed", detail=reason)
