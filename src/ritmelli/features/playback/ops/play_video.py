from ritmelli.features.library.ops.read_only import read_only
from ritmelli.features.library.state import DownloadAsked
from ritmelli.features.playback.state import Track
from ritmelli.features.queue.ops.shelved import shelved
from ritmelli.features.queue.state import DeckAsked
from ritmelli.kernel import Event, State


def play_video(state: State, video: Track, /) -> tuple[Event, ...]:
    record = shelved(state, video.ref.removeprefix("youtube:"))
    if record is not None:
        ref, title = f"shelf:{record.id}", record.title
        kept = Track(ref, title, record.duration, record.channel, record.thumb)
        return (DeckAsked(kept, 0.0, False),)
    asked = DeckAsked(video, 0.0, False)
    if read_only(state):
        return (asked,)
    return asked, DownloadAsked(video.ref, video.title, True)
