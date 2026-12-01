from ritmelli.kernel import Emit, runs
from ritmelli.ports.sound_device.effects import OpenDevices


@runs(OpenDevices, rail="devices")
def open_devices(_effect: OpenDevices, _emit: Emit, /) -> None:
    raise RuntimeError("the sound is not started")
