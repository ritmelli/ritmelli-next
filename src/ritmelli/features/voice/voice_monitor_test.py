import json

import pytest

from ritmelli.audio.effects import SetVoiceMonitor
from ritmelli.features.voice.state import VoiceState
from ritmelli.features.voice.voice_monitor import VoiceMonitor
from ritmelli.kernel import Outcome, State
from ritmelli.testing import run

SENT = VoiceMonitor(**json.loads(json.dumps(VoiceMonitor.EXAMPLE)))


@pytest.mark.parametrize(("on", "after"), [(SENT.on, True), (False, False)])
def test_one_hears_the_own_voice_in_the_headphones_or_stops_and_nothing_is_saved(
    on: bool, after: bool
) -> None:
    assert run(VoiceState(monitor=not after), VoiceMonitor(on=on)) == Outcome(
        State().put(VoiceState(monitor=after)),
        effects=(SetVoiceMonitor(after),),
    )
