from ritmelli.features.devices.ops.wanted import wanted
from ritmelli.features.playback.ops.errored import errored
from ritmelli.kernel import Outcome, Result, State, message, on
from ritmelli.ports.sound_device.effects import MicSetupEnded


@on(MicSetupEnded)
def mic_setup_ended(state: State, event: MicSetupEnded, /) -> Outcome[Result]:
    if event.error is None:
        return Outcome(state, effects=(wanted(state),))
    mic, detail = event.of.mic, event.error
    failed = message(__name__, "devices.mic_setup_failed", name=mic, detail=detail)
    return Outcome(errored(state, failed))
