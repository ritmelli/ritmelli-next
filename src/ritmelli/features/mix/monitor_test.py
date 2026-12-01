import json

import pytest

from ritmelli.audio.effects import SetMonitor
from ritmelli.features.mix.monitor import Monitor
from ritmelli.features.mix.state import MixState
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import SaveSettings
from ritmelli.testing import run

SENT = Monitor(**json.loads(json.dumps(Monitor.EXAMPLE)))


@pytest.mark.parametrize(("start", "on"), [(True, SENT.on), (False, True)])
def test_the_headphones_turn_with_the_music_in_them_and_are_saved_as_mix_monitor(
    start: bool, on: bool
) -> None:
    assert run(MixState(monitor=start), Monitor(on=on)) == Outcome(
        State().put(MixState(monitor=not start)),
        effects=(SetMonitor(not start), SaveSettings("mix.monitor", not start)),
    )
