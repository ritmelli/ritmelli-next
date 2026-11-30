from dataclasses import FrozenInstanceError

import pytest

from ritmelli.features.playback.state import Track


def test_a_track_is_frozen() -> None:
    with pytest.raises(FrozenInstanceError):
        delattr(Track("mock:one", "One"), "ref")
