from dataclasses import FrozenInstanceError

import pytest

from ritmelli.features.library.state import LibraryState
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.voice.state import VoiceState
from ritmelli.kernel import Role, State
from ritmelli.kernel.state import visible


def test_the_phone_sees_the_history_and_the_remote_does_not() -> None:
    q1 = Entry("q1", "mock:one", "One")
    zero = Track("mock:zero", "Zero")
    state = State().put(QueueState((q1,), (zero,)))
    assert visible(state, Role.REMOTE) == {"queue": {"items": (q1,)}}
    phone = {"items": (q1,), "history": (zero,), "shuffle": False}
    assert visible(state, Role.PHONE) == {"queue": phone}


def test_the_phone_sees_the_unread_files_and_not_the_rate_or_start() -> None:
    state = State().put(VoiceState()).put(PlaybackState()).put(LibraryState())
    phone = visible(state, Role.PHONE)
    names = ("rate", "asked", "starting", "unread")
    seen = [name for part in phone.values() for name in part if name in names]
    assert seen == ["unread"]


def test_an_entry_is_frozen() -> None:
    with pytest.raises(FrozenInstanceError):
        delattr(Entry("q1", "mock:one", "One"), "qid")
