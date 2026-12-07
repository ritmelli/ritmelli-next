from ritmelli.features.playback.state import Track
from ritmelli.features.queue.ops.video_id import VIDEO
from ritmelli.features.queue.state import Entry


def wants_channel(track: Track | Entry, /) -> str | None:
    source, _, target = track.ref.partition(":")
    video = target if VIDEO.fullmatch(target) else track.video or ""
    if track.channel or source != "youtube" or not VIDEO.fullmatch(video):
        return None
    return f"youtube:{video}"
