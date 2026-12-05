from ritmelli.features.autoplay.ops.look_again import look_again
from ritmelli.features.autoplay.state import EntryAdded
from ritmelli.kernel import Outcome, Result, State, on


@on(EntryAdded)
def entry_added(state: State, _event: EntryAdded, /) -> Outcome[Result]:
    return look_again(state)
