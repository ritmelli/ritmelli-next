from ritmelli.features.library.state import LibraryState
from ritmelli.features.queue.ops.video_id import VIDEO
from ritmelli.kernel import State


def ref_by_video(ref: str, video: str | None, /) -> str:
    source, _, target = ref.partition(":")
    link = source == "youtube" and not VIDEO.fullmatch(target)
    return f"youtube:{video}" if link and VIDEO.fullmatch(video or "") else ref


def video_of(state: State, ref: str, video: str | None = None, /) -> str:
    shelf = state[LibraryState].shelf
    found = next((each.youtube_id for each in shelf if f"shelf:{each.id}" == ref), None)
    return f"youtube:{found}" if found else ref_by_video(ref, video)
