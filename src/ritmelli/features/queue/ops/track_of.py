from dataclasses import replace

from ritmelli.features.playback.state import Track
from ritmelli.features.queue.ops.track_video import track_video
from ritmelli.features.queue.state import Entry
from ritmelli.kernel import State


def track_of(state: State, entry: Entry, /) -> Track:
    track = Track(
        entry.ref, entry.title, entry.duration, entry.channel, entry.thumb, entry.tempo
    )
    return replace(track, video=entry.video or track_video(state, entry.ref))
