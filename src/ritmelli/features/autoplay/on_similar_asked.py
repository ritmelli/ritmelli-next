from dataclasses import replace

from ritmelli.features.autoplay.ops.ask_similar import ask_similar
from ritmelli.features.autoplay.ops.keep_tempo import keep_tempo
from ritmelli.features.autoplay.ops.order_by_tempo import order_with_next_hour
from ritmelli.features.autoplay.ops.songs import leave_out_songs
from ritmelli.features.autoplay.ops.tempo_of import tempo_of
from ritmelli.features.autoplay.state import AutoplayState, SimilarAsked
from ritmelli.features.autoplay.tuning import MEASURE_AFTER
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.ops.follow import follow
from ritmelli.features.queue.ops.next_changed import next_changed
from ritmelli.features.queue.ops.spread_tempo import spread_tempo
from ritmelli.features.queue.ops.video_of import ref_by_video
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.clock.effects import Wait


def _id_of(ref: str | None, /) -> str | None:
    return None if ref is None else ref.partition(":")[2]


def _with_tempo_of_video(state: State, event: SimilarAsked, /) -> State:
    match state[PlaybackState].track, event.video:
        case Track(ref=ref), str(video) if (
            ref == event.track and tempo_of(state, ref) is None
        ):
            tempo = tempo_of(state, video)
            if tempo is None:
                return state
            return spread_tempo(keep_tempo(state, ref, tempo).state)
        case _:
            return state


@on(SimilarAsked)
def similar_asked(state: State, event: SimilarAsked, /) -> Outcome[Result]:
    autoplay = state[AutoplayState]
    counted = autoplay.counted
    known = _with_tempo_of_video(state, event)
    match state[PlaybackState].track, event.new_track:
        case Track(ref=ref, video=video) as track, True if _id_of(
            seen := ref_by_video(ref, video)
        ) != _id_of(counted):
            counted, new, started = seen, True, (track,)
            known = known if seen == ref else follow(known, track)
        case _:
            new, started = False, ()
    settled = autoplay.settled and not new
    wait = (Wait(MEASURE_AFTER, lane="autoplay.settle"),) if new else ()
    kept = replace(known[AutoplayState], settled=settled, counted=counted)
    filled = order_with_next_hour(leave_out_songs(known.put(kept), started))
    left = filled.state
    effects = (*ask_similar(left), *wait, *filled.effects)
    events = (*next_changed(state, known), *filled.events)
    return Outcome(left, effects=effects, events=events)
