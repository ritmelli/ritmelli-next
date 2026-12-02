from ritmelli.kernel import Emit, runs
from ritmelli.ports.sound_device.effects import (
    DevicesFailed,
    DevicesOpened,
    OpenDevices,
)
from ritmelli.ports.sound_device.start import reopen, started


@runs(OpenDevices, rail="devices")
def open_devices(effect: OpenDevices, emit: Emit, /) -> None:
    if not started():
        raise RuntimeError("the sound is not started")
    try:
        opened = reopen(effect.mic, effect.headphones)
    except Exception as error:
        emit(DevicesFailed(effect, str(error)))
    else:
        emit(DevicesOpened(effect, opened.mic, opened.headphones))
