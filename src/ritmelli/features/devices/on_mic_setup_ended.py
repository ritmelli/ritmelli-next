from ritmelli.features.devices.ops.wanted import wanted
from ritmelli.features.playback.ops.errored import errored
from ritmelli.kernel import Outcome, Result, State, message, on
from ritmelli.ports.sound_device.effects import MicSetupEnded


@on(MicSetupEnded)
def mic_setup_ended(state: State, event: MicSetupEnded, /) -> Outcome[Result]:
    if event.error is None:
        return Outcome(state, effects=(wanted(state),))
    not_ready = message(__name__, "devices.mic_not_ready", name=event.of.mic)
    return Outcome(errored(state, not_ready))
