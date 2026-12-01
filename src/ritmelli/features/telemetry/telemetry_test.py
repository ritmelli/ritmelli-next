import json

import pytest

from ritmelli.features.telemetry.state import TelemetryState
from ritmelli.features.telemetry.telemetry import Telemetry
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import SaveSettings
from ritmelli.testing import run

SENT = Telemetry(**json.loads(json.dumps(Telemetry.EXAMPLE)))


@pytest.mark.parametrize(("on", "choice"), [(True, "on"), (SENT.on, "off")])
def test_the_choice_holds_and_is_saved_with_the_version_of_the_text_shown_now(
    on: bool, choice: str
) -> None:
    assert run(TelemetryState(), Telemetry(on=on)) == Outcome(
        State().put(TelemetryState(choice=choice, text_version="2")),
        effects=(
            SaveSettings("telemetry.choice", choice),
            SaveSettings("telemetry.text_version", "2"),
        ),
    )
