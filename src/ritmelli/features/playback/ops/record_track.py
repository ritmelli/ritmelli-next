from ritmelli.features.autoplay.ops.tempo_of import tempo_of
from ritmelli.features.library.state import Record
from ritmelli.features.playback.state import Track
from ritmelli.kernel import State


def record_track(state: State, record: Record, /) -> Track:
    ref = f"shelf:{record.id}"
    tempo = tempo_of(state, ref)
    return Track(
        ref,
        record.title,
        record.duration,
        record.channel,
        record.thumb,
        tempo,
        record.youtube_id,
    )
