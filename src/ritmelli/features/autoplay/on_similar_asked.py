from dataclasses import replace

from ritmelli.features.autoplay.ops.ask_similar import ask_similar
from ritmelli.features.autoplay.ops.order_by_tempo import order_by_tempo
from ritmelli.features.autoplay.ops.tempo_of import tempo_of
from ritmelli.features.autoplay.state import AutoplayState, SimilarAsked, VideoTempo
from ritmelli.features.autoplay.tuning import MEASURE_AFTER
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.ops.next_changed import next_changed
from ritmelli.features.queue.ops.spread_tempo import spread_tempo
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.clock.effects import Wait


def _id_of(ref: str | None, /) -> str | None:
    return None if ref is None else ref.partition(":")[2]


def _with_tempo_of_video(state: State, event: SimilarAsked, /) -> State:
    autoplay = state[AutoplayState]
    match state[PlaybackState].track, event.video:
        case Track(ref=ref), str(video) if tempo_of(state, ref) is None:
            tempo = tempo_of(state, video)
            if tempo is None:
                return state
            analyzed = (*autoplay.analyzed, VideoTempo(ref, tempo))
            return spread_tempo(state.put(replace(autoplay, analyzed=analyzed)))
        case _:
            return state


@on(SimilarAsked)
def similar_asked(state: State, event: SimilarAsked, /) -> Outcome[Result]:
    autoplay = state[AutoplayState]
    counted = autoplay.counted
    match state[PlaybackState].track:
        case Track(ref=ref) if event.new_track and _id_of(ref) != _id_of(counted):
            counted, new = ref, True
        case _:
            new = False
    settled = autoplay.settled and not new
    wait = (Wait(MEASURE_AFTER, lane="autoplay.settle"),) if new else ()
    known = _with_tempo_of_video(state, event)
    kept = replace(known[AutoplayState], settled=settled, counted=counted)
    left = order_by_tempo(known.put(kept))
    effects = (*ask_similar(state), *wait)
    return Outcome(left, effects=effects, events=next_changed(state, left))
