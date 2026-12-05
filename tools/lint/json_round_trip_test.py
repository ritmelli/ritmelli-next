import ast
from pathlib import Path

import json_round_trip as rule
import pytest

OCCURRENCES = {
    "#468": (11, "SENT = Telemetry(**json.loads(json.dumps(Telemetry.EXAMPLE)))"),
    "#742": (27, "example = PlayNow(**json.loads(json.dumps(PlayNow.EXAMPLE)))"),
    "#842": (11, "SENT = MicVolume(**json.loads(json.dumps(MicVolume.EXAMPLE)))"),
    "#849": (
        10,
        "SENT = ChooseDevices(**json.loads(json.dumps(ChooseDevices.EXAMPLE)))",
    ),
}
LOADS_AND_DUMPS_APART = """\
again = decode(type(command), json.loads(encode(command)))
print(json.dumps(answer))
"""


def flagged(source: str) -> list[int]:
    found = rule.check(Path("src/ritmelli/a_test.py"), ast.parse(source), source)
    return [line for line, _ in found]


@pytest.mark.parametrize("pr", OCCURRENCES)
def test_it_flags_each_occurrence_at_its_line(pr: str) -> None:
    line, text = OCCURRENCES[pr]
    assert flagged("\n" * (line - 1) + text) == [line]


def test_loads_and_dumps_apart_pass() -> None:
    assert flagged(LOADS_AND_DUMPS_APART) == []
