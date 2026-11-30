from dataclasses import FrozenInstanceError

import pytest

from ritmelli.features.playback.state import Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import Role, State
from ritmelli.kernel.state import visible


def test_the_phone_and_the_remote_see_the_queue_and_not_the_history() -> None:
    q1 = Entry("q1", "mock:one", "One")
    state = State().put(QueueState((q1,), (Track("mock:zero", "Zero"),)))
    assert visible(state, Role.REMOTE) == {"queue": {"items": (q1,)}}
    assert visible(state, Role.PHONE) == {"queue": {"items": (q1,), "shuffle": False}}


def test_an_entry_is_frozen() -> None:
    with pytest.raises(FrozenInstanceError):
        delattr(Entry("q1", "mock:one", "One"), "qid")
