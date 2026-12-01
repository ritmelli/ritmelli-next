import json

import pytest

from ritmelli.features.telemetry.state import TelemetryState
from ritmelli.features.telemetry.telemetry import Telemetry
from ritmelli.kernel import Outcome, State
from ritmelli.kernel.codec import decode
from ritmelli.storage.effects import SaveSettings
from ritmelli.testing import run


@pytest.mark.parametrize(
    ("start", "on", "choice"),
    [(TelemetryState("off", "1"), True, "on"), (TelemetryState(), False, "off")],
)
def test_the_choice_holds_and_is_saved_with_the_version_of_the_text_shown_now(
    start: TelemetryState, on: bool, choice: str
) -> None:
    assert run(start, Telemetry(on=on)) == Outcome(
        State().put(TelemetryState(choice=choice, text_version="2")),
        effects=(
            SaveSettings("telemetry.choice", choice),
            SaveSettings("telemetry.text_version", "2"),
        ),
    )


def test_the_example_the_checks_send_as_json_refuses_the_sending() -> None:
    sent = decode(Telemetry, json.loads(json.dumps(Telemetry.EXAMPLE)))
    assert sent == Telemetry(on=False)
