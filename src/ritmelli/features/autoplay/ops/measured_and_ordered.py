from dataclasses import replace

from ritmelli.features.autoplay.ops.measured import measured
from ritmelli.features.autoplay.ops.order_by_tempo import order_by_tempo
from ritmelli.features.library.state import Tempo
from ritmelli.features.queue.ops.next_changed import next_changed
from ritmelli.kernel import Outcome, Result, State


def measured_and_ordered(state: State, video: str, tempo: Tempo, /) -> Outcome[Result]:
    done = measured(state, video, tempo)
    ordered = order_by_tempo(done.state)
    changed = next_changed(done.state, ordered)
    return replace(done, state=ordered, events=(*done.events, *changed))
