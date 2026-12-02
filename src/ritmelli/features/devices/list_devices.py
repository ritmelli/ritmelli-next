"""List the microphones and the outputs Windows has connected, and its defaults, as the
watch of the sound read them last. It changes nothing.
See the GET /api/devices in `server.py:2309-2321` of `v0.7.0` and
`engine.py:650-660` of `v0.7.0`.
"""

from dataclasses import dataclass

from ritmelli.features.devices.state import DevicesState
from ritmelli.kernel import Command, Outcome, Result, Role, State, command


@dataclass(frozen=True)
class DeviceList(Result):
    inputs: tuple[str, ...]
    outputs: tuple[str, ...]
    default_input: str | None
    default_output: str | None


@command(roles={Role.PC, Role.PHONE}, example={})
@dataclass(frozen=True)
class ListDevices(Command):
    def apply(self, state: State, /) -> Outcome[DeviceList]:
        now = state[DevicesState]
        listed = DeviceList(
            now.inputs, now.outputs, now.default_input, now.default_output
        )
        return Outcome(state, result=listed)
