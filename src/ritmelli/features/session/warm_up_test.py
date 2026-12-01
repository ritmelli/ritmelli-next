import json

from ritmelli.features.session.warm_up import WarmUp
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import WarmSources
from ritmelli.testing import run


def test_the_example_asks_the_sources_to_warm_and_changes_nothing() -> None:
    example = WarmUp(**json.loads(json.dumps(WarmUp.EXAMPLE)))
    assert run(State(), example) == Outcome(State(), effects=(WarmSources(),))
