from ritmelli.features.playback.state import Track
from ritmelli.features.queue.ops.video_id import VIDEO
from ritmelli.features.queue.state import Entry


def wants_channel(track: Track | Entry, /) -> bool:
    video = track.ref.removeprefix("youtube:")
    return not track.channel and VIDEO.fullmatch(video) is not None
