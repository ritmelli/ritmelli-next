from dataclasses import replace

from ritmelli.features.autoplay.ops.next_hour import next_hour
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.autoplay.tuning import AT_END
from ritmelli.features.library.ops.analysis_due import analysis_due
from ritmelli.features.library.ops.played import played
from ritmelli.features.library.ops.video_left import video_left
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.ops.retire import VIDEO_KEY
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import State


def unmeasured(state: State, /) -> dict[str, float | None]:
    items, track = state[QueueState].items, state[PlaybackState].track
    tail = len(items)
    while tail and items[tail - 1].similar:
        tail -= 1
    measured = {each.ref for each in state[AutoplayState].analyzed}
    on_deck = (replace(track, ref=video_left(state, track.ref)),) if track else ()
    hour = next_hour(state, items[tail:], int(AT_END))
    return {
        each.ref: each.duration
        for each in (*on_deck, *items[tail - 1 : tail], *hour)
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
