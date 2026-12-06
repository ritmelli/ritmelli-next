from ritmelli.features.queue.ops.video_of import video_of
from ritmelli.kernel import State
from ritmelli.sources.effects import Resolved
from ritmelli.storage.effects import AudioFound


def ref_by_id(state: State, found: Resolved | AudioFound, /) -> str | None:
    if isinstance(found, AudioFound):
        record = f"shelf:{found.of.record}"
        video = video_of(state, record)
        return None if video == record else video
    return None if found.id is None else f"youtube:{found.id}"
