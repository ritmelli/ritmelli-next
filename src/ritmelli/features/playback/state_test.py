import json
from dataclasses import FrozenInstanceError

import pytest

from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import Role, State
from ritmelli.kernel.codec import encode
from ritmelli.kernel.state import visible


def test_a_track_is_frozen() -> None:
    with pytest.raises(FrozenInstanceError):
        delattr(Track("mock:one", "One"), "ref")


def test_the_page_gets_the_video_of_the_track_on_the_deck() -> None:
    deck = State().put(PlaybackState(Track("shelf:r1", "One", video="abcdefghijk")))
    page = json.loads(encode(visible(deck, Role.REMOTE)))
    assert page["playback"]["track"]["video"] == "abcdefghijk"
