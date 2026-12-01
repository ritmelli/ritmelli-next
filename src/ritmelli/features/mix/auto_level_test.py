import pytest

from ritmelli.audio.effects import SetAutoLevel
from ritmelli.features.mix.auto_level import AutoLevel
from ritmelli.features.mix.state import MixState
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import SaveSettings
from ritmelli.testing import run


def test_off_turns_the_level_off_and_saves_it_as_mix_auto_level() -> None:
    assert run(MixState(volume=0.3), AutoLevel(on=False)) == Outcome(
        State().put(MixState(volume=0.3, auto_level=False)),
        effects=(SetAutoLevel(False), SaveSettings("mix.auto_level", False)),
    )


@pytest.mark.parametrize("start", [True, False])
def test_on_turns_the_level_on_and_saves_it_as_mix_auto_level(start: bool) -> None:
    on = (AutoLevel.EXAMPLE or {}).get("on")
    assert isinstance(on, bool)
    assert run(MixState(auto_level=start), AutoLevel(on)) == Outcome(
        State().put(MixState(auto_level=True)),
        effects=(SetAutoLevel(True), SaveSettings("mix.auto_level", True)),
    )
