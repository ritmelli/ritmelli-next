from dataclasses import replace

from ritmelli.features.autoplay.ops.ask_similar import ask_similar
from ritmelli.features.autoplay.ops.ask_tempo import ask_tempo
from ritmelli.features.autoplay.ops.look_again import look_again
from ritmelli.features.autoplay.ops.measure_after_planning import measure_after_planning
from ritmelli.features.autoplay.ops.unmeasured import hour_ahead
from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import DeckSettled
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.clock.effects import Waited
from ritmelli.sources.effects import FindAlbumTrack


@on(Waited)
def waited(state: State, event: Waited, /) -> Outcome[Result]:
    lane = event.of.lane
    if lane is None:
        return _failed_lookup_waited(state)
    if lane.startswith("autoplay.failed:"):
        return _failed_waited(state, lane.removeprefix("autoplay.failed:"))
    if lane == "autoplay.similar":
        return Outcome(state, effects=ask_similar(state))
    if lane == "autoplay.settle":
        settled = look_again(state.put(replace(state[AutoplayState], settled=True)))
        return replace(settled, events=(*settled.events, DeckSettled()))
    measuring = state[AutoplayState].analyzing
    if measuring is not None:
        return measure_after_planning(state, measuring)
    return ask_tempo(state)


def _failed_waited(state: State, video: str, /) -> Outcome[Result]:
    autoplay = state[AutoplayState]
    failure = VideoTempo(video, None)
    kept = tuple(each for each in autoplay.analyzed if each != failure)
    return look_again(state.put(replace(autoplay, analyzed=kept)))


def _failed_lookup_waited(state: State, /) -> Outcome[Result]:
    autoplay = state[AutoplayState]
    oldest, later = autoplay.failed_lookups[0], autoplay.failed_lookups[1:]
    left = state.put(replace(autoplay, failed_lookups=later))
    items = state[QueueState].items
    known = any(each.ref == oldest.hit.ref for each in autoplay.looked_up)
    queued = any(each.similar and each.ref == oldest.hit.ref for each in items)
    ahead = autoplay.on and oldest.hit.ref in {each.ref for each in hour_ahead(state)}
    wanted = queued or ahead
    again = (FindAlbumTrack(oldest.hit, oldest.kind),) if wanted and not known else ()
    return Outcome(left, effects=again)
