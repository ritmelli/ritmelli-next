from dataclasses import replace

from ritmelli.features.autoplay.ops.next_hour import next_hour
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.autoplay.tuning import AT_END
from ritmelli.features.library.ops.analysis_due import analysis_due
from ritmelli.features.library.ops.played import played
from ritmelli.features.library.ops.video_left import video_left
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.ops.retire import VIDEO_KEY
from ritmelli.features.queue.ops.video_of import ref_by_video
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State


def _tail(items: tuple[Entry, ...], /) -> int:
    tail = len(items)
    while tail and items[tail - 1].similar:
        tail -= 1
    return tail


def hour_ahead(state: State, /) -> list[Entry]:
    items = state[QueueState].items
    return next_hour(state, items[_tail(items) :], int(AT_END))


def unmeasured(state: State, /) -> dict[str, float | None]:
    items, track = state[QueueState].items, state[PlaybackState].track
    tail = _tail(items)
    measured = {each.ref for each in state[AutoplayState].analyzed}
    on_deck = (
        (replace(track, ref=ref_by_video(video_left(state, track.ref), track.video)),)
        if track
        else ()
    )
    chosen = (
        replace(each, ref=ref_by_video(each.ref, each.video))
        for each in items[tail - 1 : tail]
    )
    return {
        each.ref: each.duration
        for each in (*on_deck, *chosen, *hour_ahead(state))
        if _due(state, each.ref, measured)
    }


def _due(state: State, ref: str, measured: set[str], /) -> bool:
    record = played(state, ref)
    if record is not None:
        return analysis_due(state, record)
    deck = state[PlaybackState].track
    on_deck = deck is not None and deck.ref == ref
    video = VIDEO_KEY.fullmatch(ref) is not None
    return (ref.startswith("youtube:") if on_deck else video) and ref not in measured
