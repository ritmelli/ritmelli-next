"""Delete a record from the shelf, and its file. The deck, or a quick sound on top,
keeps playing it, or the next deck holds it for a transition, and the file goes when
the sound lets go of it, unless the record is saved again first or the library of
v0.7.0 lists the file. The record leaves the queue and the history, and stays out of
both when it leaves the deck. A record off the shelf refuses, and so does a delete
while the shelf file did not open. As the DELETE /api/library/{iid} in
`server.py:2090-2099` of `v0.7.0`."""

from dataclasses import dataclass, replace

from ritmelli.features.library.ops.read_only import read_only
from ritmelli.features.library.state import LibraryState
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.ops.forget import forget
from ritmelli.features.queue.ops.next_changed import next_changed
from ritmelli.features.queue.state import QueueState
from ritmelli.features.transition.ops.prepared import prepared
from ritmelli.features.transition.state import TransitionState
from ritmelli.kernel import Command, Outcome, Rejected, Result, Role, State, command
from ritmelli.storage.effects import DeleteAudio, SaveShelf


def _on_next_deck(state: State, ref: str, /) -> bool:
    transition = state[TransitionState]
    qid = transition.qid if prepared(state) else None
    queued = (each.ref for each in state[QueueState].items if each.qid == qid)
    armed = (transition.armed.entry.ref,) if transition.armed else ()
    return ref in (*queued, *armed)


@command(roles={Role.PC, Role.PHONE}, example={"id": "r1"})
@dataclass(frozen=True)
class Delete(Command):
    """id is the record."""

    id: str

    def apply(self, state: State, /) -> Outcome[Result]:
        library = state[LibraryState]
        if read_only(state):
            return Outcome(state, rejected=Rejected("library.read_only"))
        shelf = tuple(each for each in library.shelf if each.id != self.id)
        if shelf == library.shelf:
            return Outcome(state, rejected=Rejected("library.missing"))
        ref = f"shelf:{self.id}"
        deck = state[PlaybackState]
        on_deck = deck.track is not None and deck.track.ref == ref
        on_top = any(sound.ref == ref for sound in deck.on_top)
        in_use = on_deck or on_top or _on_next_deck(state, ref)
        left = forget(state.put(replace(library, shelf=shelf)), ref)
        deleted = (SaveShelf(shelf), DeleteAudio(self.id, in_use))
        return Outcome(left, effects=deleted, events=next_changed(state, left))
