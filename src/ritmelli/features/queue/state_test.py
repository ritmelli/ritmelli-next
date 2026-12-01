from dataclasses import FrozenInstanceError

import pytest

from ritmelli.features.library.state import LibraryState
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.voice.state import VoiceState
from ritmelli.kernel import Role, State
from ritmelli.kernel.state import visible


def test_the_phone_and_the_remote_see_the_queue_and_not_the_history() -> None:
    q1 = Entry("q1", "mock:one", "One")
    state = State().put(QueueState((q1,), (Track("mock:zero", "Zero"),)))
    assert visible(state, Role.REMOTE) == {"queue": {"items": (q1,)}}
    assert visible(state, Role.PHONE) == {"queue": {"items": (q1,), "shuffle": False}}


def test_the_phone_sees_the_unread_files_and_not_the_seed_rate_or_start() -> None:
    voice = VoiceState(rate=44100, asked="robot")
    state = State().put(QueueState(seed=7)).put(voice).put(PlaybackState(starting=True))
    unread = LibraryState(unread=("library/library.json",))
    phone = visible(state.put(unread), Role.PHONE)
    names = ("seed", "rate", "asked", "starting", "unread")
    seen = [name for part in phone.values() for name in part if name in names]
    assert seen == ["unread"]


def test_an_entry_is_frozen() -> None:
    with pytest.raises(FrozenInstanceError):
        delattr(Entry("q1", "mock:one", "One"), "qid")
