from dataclasses import replace

from ritmelli.features.autoplay.ops.ask_album_tracks import wanted_lookups
from ritmelli.features.autoplay.ops.ask_similar import ask_similar
from ritmelli.features.autoplay.ops.ask_tempo import ask_tempo
from ritmelli.features.autoplay.ops.look_again import look_again
from ritmelli.features.autoplay.ops.measure_after_planning import measure_after_planning
from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.autoplay.tuning import ALBUM_LOOKUPS_AT_ONCE
from ritmelli.features.library.state import DeckSettled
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
        return ask_similar(state)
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
    ref = oldest.hit.ref
    known = any(each.ref == ref for each in autoplay.looked_up)
    room = len(autoplay.looking_up) < ALBUM_LOOKUPS_AT_ONCE
    if ref not in wanted_lookups(left) or known or not room:
        return Outcome(left)
    looking = (*autoplay.looking_up, ref)
    kept = left.put(replace(left[AutoplayState], looking_up=looking))
    return Outcome(kept, effects=(FindAlbumTrack(oldest.hit, oldest.kind),))
