from ritmelli.features.library.state import LibraryState
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.state import QueueState
from ritmelli.features.transition.ops.prepared import prepared
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import State


def _on_next_deck(state: State, ref: str, /) -> bool:
    transition = state[TransitionState]
    qid = transition.qid if prepared(state) else None
    queued = (each.ref for each in state[QueueState].items if each.qid == qid)
    armed = (transition.armed.entry.ref,) if transition.armed else ()
    return ref in (*queued, *armed)


def in_use(state: State, ref: str, /) -> bool:
    deck = state[PlaybackState]
    on_deck = deck.track is not None and deck.track.ref == ref
    on_top = any(sound.ref == ref for sound in deck.on_top)
    analyzing = ref == f"shelf:{state[LibraryState].analyzing}"
    return on_deck or on_top or analyzing or _on_next_deck(state, ref)
