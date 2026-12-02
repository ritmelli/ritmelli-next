from ritmelli.sources.effects import Resolve
from ritmelli.storage.effects import FindAudio


def find_stream(ref: str, lane: str, /) -> Resolve | FindAudio:
    record = ref.removeprefix("shelf:")
    if record != ref:
        return FindAudio(record, lane=lane)
    return Resolve(ref, lane=lane)
