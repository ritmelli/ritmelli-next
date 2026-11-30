from dataclasses import FrozenInstanceError

import pytest

from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Role, State
from ritmelli.kernel.state import visible


def test_the_remote_sees_the_track_its_status_and_anchor_and_the_phone_all() -> None:
    one = Track("mock:one", "One")
    state = State().put(PlaybackState(track=one, status="loading"))
    seen = {"track": one, "status": "loading", "anchor": None}
    rest = {"error": None, "repeat": False, "on_top": (), "gain_db": None}
    assert visible(state, Role.REMOTE) == {"playback": seen}
    assert visible(state, Role.PHONE) == {"playback": {**seen, **rest}}


def test_a_track_is_frozen() -> None:
    with pytest.raises(FrozenInstanceError):
        delattr(Track("mock:one", "One"), "ref")
