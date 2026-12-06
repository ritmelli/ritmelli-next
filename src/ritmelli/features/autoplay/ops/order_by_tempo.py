import math
from dataclasses import replace

from ritmelli.features.autoplay.ops.artists import artists
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.autoplay.tuning import REACH, SAME_ARTIST
from ritmelli.features.library.ops.played import played
from ritmelli.features.library.state import Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.ops.video_of import video_of
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import State


def _tempo(state: State, ref: str, /) -> Tempo | None:
    record = played(state, ref)
    if record is not None and record.tempo is not None:
        return record.tempo
    ref = video_of(state, ref)
    analyzed = state[AutoplayState].analyzed
    return next((each.tempo for each in analyzed if each.ref == ref), None)


def _cost(tempo: Tempo | None, cursor: float | None, no_beat: bool, /) -> float:
    if tempo is None or tempo.start is None or cursor is None:
        return 2.0
    rise = (math.log2(tempo.start) - math.log2(cursor)) % 1.0
    if no_beat:
        return 3.0 + rise
    if rise <= REACH:
        return rise
    if 1.0 - rise <= REACH:
        return 1.0 + (1.0 - rise)
    return 3.0 + rise


def _free(entry: Entry, held: str | None, /) -> bool:
    return entry.similar and not entry.pinned and entry.qid != held


def _climb(state: State, left: list[Entry], before: list[Entry | Track]) -> list[Entry]:
    tempos = [_tempo(state, each.ref) for each in before]
    nearest = next(iter(tempos), None)
    sides = [each.end or each.start for each in tempos if each is not None]
    known = next((bpm for bpm in sides if bpm is not None), None)
    cursor = known if nearest is not None else None
    no_beat = nearest is not None and nearest.end is None
    last = next((artists(each) for each in before), frozenset[str]())
    chosen: list[Entry] = []
    for _ in range(len(left)):
        costs = [
            _cost(_tempo(state, each.ref), cursor, no_beat)
            + SAME_ARTIST * bool(artists(each) & last)
            for each in left
        ]
        pick = left.pop(costs.index(min(costs)))
        chosen.append(pick)
        last, tempo = artists(pick), _tempo(state, pick.ref)
        if tempo is not None:
            cursor = tempo.end or tempo.start or cursor
            no_beat = tempo.end is None
    return chosen


def order_by_tempo(state: State, /) -> State:
    queue, track = state[QueueState], state[PlaybackState].track
    items, start = queue.items, len(queue.items)
    first = items[0].qid if items else None
    held = first if first == state[TransitionState].qid else None
    while start and _free(items[start - 1], held):
        start -= 1
    deck = [track] if track is not None else []
    chosen = _climb(state, list(items[start:]), [*reversed(items[:start]), *deck])
    moved = {each.qid for each in chosen}
    kept = tuple(qid for qid in queue.built_order if qid not in moved)
    order = (*kept, *(each.qid for each in chosen)) if queue.shuffle else ()
    left = replace(queue, items=(*items[:start], *chosen), built_order=order)
    return state.put(left)
