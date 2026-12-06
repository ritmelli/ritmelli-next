from ritmelli.features.autoplay.ops.tempo_of import tempo_of
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.playback.state import Track
from ritmelli.features.queue.ops.track_video import track_video
from ritmelli.kernel import State


def record_track(state: State, record: Record, /) -> Track:
    ref = f"shelf:{record.id}"
    tempo = tempo_of(state, ref)
    downloads = state[LibraryState].downloads
    fetched = next((each.id for each in downloads if each.record_id == record.id), "")
    video = track_video(state, fetched) or record.youtube_id
    return Track(
        ref, record.title, record.duration, record.channel, record.thumb, tempo, video
    )
