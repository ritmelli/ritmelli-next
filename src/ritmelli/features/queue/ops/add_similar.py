from dataclasses import replace

from ritmelli.features.autoplay.ops.tempo_of import tempo_of
from ritmelli.features.queue.ops.numbered import numbered
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State
from ritmelli.sources.effects import Similar


def add_similar(state: State, tracks: tuple[Similar, ...], /) -> State:
    for each in tracks:
        hit = each.hit
        found = Entry(
            "",
            hit.ref,
            hit.title,
            hit.duration,
            hit.channel,
            hit.thumb,
            similar=True,
            kind=each.kind,
        )
        tempo = tempo_of(state, hit.ref)
        state, entry = numbered(state, replace(found, tempo=tempo))
        queue = state[QueueState]
        order = (*queue.built_order, entry.qid) if queue.shuffle else ()
        left = replace(queue, items=(*queue.items, entry), built_order=order)
        state = state.put(left)
    return state
