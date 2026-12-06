from ritmelli.features.queue.state import ChannelWanted
from ritmelli.features.queue.tuning import CHANNEL_AFTER
from ritmelli.kernel import Outcome, Result, State, on
from ritmelli.ports.clock.effects import Wait


@on(ChannelWanted)
def channel_wanted(state: State, _event: ChannelWanted, /) -> Outcome[Result]:
    return Outcome(state, effects=(Wait(CHANNEL_AFTER, lane="queue.channel"),))
