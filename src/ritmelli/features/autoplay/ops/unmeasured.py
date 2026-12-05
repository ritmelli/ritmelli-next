from ritmelli.features.autoplay.ops.next_hour import next_hour
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.autoplay.tuning import AT_END
from ritmelli.features.library.ops.played import played
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.ops.retire import VIDEO_KEY
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import State


def unmeasured(state: State, /) -> dict[str, float]:
    items, track = state[QueueState].items, state[PlaybackState].track
    tail = len(items)
    while tail and items[tail - 1].similar:
        tail -= 1
    measured = {each.ref for each in state[AutoplayState].analyzed}
    on_deck = (track,) if track else ()
    hour = next_hour(state, items[tail:], int(AT_END))
    return {
        each.ref: each.duration
        for each in (*on_deck, *items[tail - 1 : tail], *hour)
        if each.duration
        and VIDEO_KEY.fullmatch(each.ref)
        and each.ref not in measured
        and played(state, each.ref) is None
    }
