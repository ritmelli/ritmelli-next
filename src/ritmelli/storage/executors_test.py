import pytest

from ritmelli.kernel.effect import executors
from ritmelli.storage.effects import (
    AudioReleased,
    DeleteAudio,
    FindAudio,
    SavePhones,
    SaveSettings,
    SaveShelf,
)


@pytest.mark.parametrize("mode", ["mock", "run"])
def test_each_mode_runs_exactly_the_effects_of_storage(mode: str) -> None:
    assert set(executors(mode, ("ritmelli.storage",))) == {
        SaveSettings,
        SaveShelf,
        FindAudio,
        DeleteAudio,
        AudioReleased,
        SavePhones,
    }
