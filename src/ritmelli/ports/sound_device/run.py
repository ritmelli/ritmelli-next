from ritmelli.kernel import Emit, runs
from ritmelli.machine.installed import MIC_TASK
from ritmelli.machine.tasks import run_to_end
from ritmelli.ports.sound_device.effects import (
    DevicesFailed,
    DevicesOpened,
    MicSetupEnded,
    OpenDevices,
    RunMicSetup,
)
from ritmelli.ports.sound_device.start import reopen, report_filter, started


@runs(OpenDevices, rail="devices")
def open_devices(effect: OpenDevices, emit: Emit, /) -> None:
    if not started():
        raise RuntimeError("the sound is not started")
    try:
        opened, target = reopen(effect.mic, effect.headphones)
    except Exception as error:
        emit(DevicesFailed(effect, str(error)))
    else:
        emit(DevicesOpened(effect, opened.mic, opened.headphones))
        report_filter(emit, opened.mic, target)


@runs(RunMicSetup, rail="devices")
def run_mic_setup(effect: RunMicSetup, emit: Emit, /) -> None:
    emit(MicSetupEnded(effect, run_to_end(MIC_TASK)))
