from dataclasses import replace

from ritmelli.features.devices.state import DevicesState
from ritmelli.kernel import Outcome, Result, State
from ritmelli.ports.clock.effects import Wait
from ritmelli.ports.sound_device.tuning import WATCH_S


def unopened(state: State, /) -> Outcome[Result]:
    closed = replace(state[DevicesState], active_mic=None, active_headphones=None)
    again = Wait(WATCH_S, lane="devices.again")
    return Outcome(state.put(closed), effects=(again,))
