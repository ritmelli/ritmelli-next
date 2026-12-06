from ritmelli.features.queue.ops.video_of import video_of
from ritmelli.kernel import State


def track_video(state: State, ref: str, /) -> str | None:
    source, _, video = video_of(state, ref).partition(":")
    return video if source == "youtube" else None
