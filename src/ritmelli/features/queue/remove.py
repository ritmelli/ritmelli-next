"""Remove: the entry leaves the queue and the built order of shuffle. A similar entry of
autoplay that a person removed does not come back in this session. An entry that already
left refuses. See `server.py:1358-1365` of `v0.7.0` and
`automatico.py:71-74` of `v0.7.0`.
"""

from dataclasses import dataclass, replace

from ritmelli.features.autoplay.ops.refuse import refuse
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import Command, Outcome, Rejected, Result, Role, State, command


@command(roles={Role.PC, Role.PHONE, Role.REMOTE}, example={"qid": "q1"})
@dataclass(frozen=True)
class Remove(Command):
    """qid is the entry of the queue."""

    qid: str

    def apply(self, state: State, /) -> Outcome[Result]:
        queue = state[QueueState]
        gone = tuple(item for item in queue.items if item.qid == self.qid)
        if not gone:
            return Outcome(state, rejected=Rejected("queue.gone"))
        items = tuple(item for item in queue.items if item.qid != self.qid)
        order = tuple(qid for qid in queue.built_order if qid != self.qid)
        left = replace(queue, items=items, built_order=order)
        return Outcome(refuse(state.put(left), gone))
