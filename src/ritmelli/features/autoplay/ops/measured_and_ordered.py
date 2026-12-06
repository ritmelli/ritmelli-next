from dataclasses import replace

from ritmelli.features.autoplay.ops.ask_tempo import ask_tempo
from ritmelli.features.autoplay.ops.keep_tempo import keep_tempo
from ritmelli.features.autoplay.ops.order_by_tempo import order_with_next_hour
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.library.state import Tempo
from ritmelli.features.queue.ops.next_changed import next_changed
from ritmelli.features.queue.ops.spread_tempo import spread_tempo
from ritmelli.kernel import Outcome, Result, State


def measured_and_ordered(state: State, video: str, tempo: Tempo, /) -> Outcome[Result]:
    kept = keep_tempo(state, video, tempo)
    analyzing = state[AutoplayState].analyzing or video
    linked = keep_tempo(kept.state, analyzing, tempo).state
    done = ask_tempo(spread_tempo(linked))
    asked = order_with_next_hour(done.state)
    ordered = asked.state
    effects = (*kept.effects, *done.effects, *asked.effects)
    changed = next_changed(done.state, ordered)
    events = (*done.events, *changed)
    return replace(done, state=ordered, effects=effects, events=events)
