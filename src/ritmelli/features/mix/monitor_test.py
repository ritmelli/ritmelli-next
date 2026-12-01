import json

import pytest

from ritmelli.audio.effects import SetMonitor
from ritmelli.features.mix.monitor import Monitor
from ritmelli.features.mix.state import MixState
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import SaveSettings
from ritmelli.testing import run

SENT = Monitor(**json.loads(json.dumps(Monitor.EXAMPLE)))


@pytest.mark.parametrize(("on", "after"), [(SENT.on, False), (True, True)])
def test_the_headphones_turn_with_the_music_in_them_and_are_saved_as_mix_monitor(
    on: bool, after: bool
) -> None:
    assert run(MixState(monitor=True), Monitor(on=on)) == Outcome(
        State().put(MixState(monitor=after)),
        effects=(SetMonitor(after), SaveSettings("mix.monitor", after)),
    )
