import threading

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

_one_task_run = threading.Lock()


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
    def setup() -> None:
        with _one_task_run:
            error = run_to_end(MIC_TASK)
        if error is not None:
            print(f"mic setup: {error!a}")
        emit(MicSetupEnded(effect, error))

    threading.Thread(target=setup, daemon=True).start()
