from dataclasses import FrozenInstanceError

import pytest

from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Role, State
from ritmelli.kernel.state import visible


def test_the_remote_sees_the_track_and_its_status_and_the_phone_the_error_too() -> None:
    one = Track("mock:one", "One")
    state = State().put(PlaybackState(track=one, status="loading"))
    seen = {"track": one, "status": "loading"}
    assert visible(state, Role.REMOTE) == {"playback": seen}
    assert visible(state, Role.PHONE) == {"playback": {**seen, "error": None}}


def test_a_track_is_frozen() -> None:
    with pytest.raises(FrozenInstanceError):
        delattr(Track("mock:one", "One"), "ref")
