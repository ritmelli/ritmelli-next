from ritmelli.sources.effects import Resolved
from ritmelli.storage.effects import AudioFound


def ref_by_id(found: Resolved | AudioFound, /) -> str | None:
    if isinstance(found, AudioFound) or found.id is None:
        return None
    source, _, _ = found.of.ref.partition(":")
    return f"{source}:{found.id}"
