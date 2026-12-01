from ritmelli.kernel import Emit, runs
from ritmelli.ports.sound_device.effects import (
    DevicesFailed,
    DevicesOpened,
    OpenDevices,
)

DEFAULT = "Mock device"


@runs(OpenDevices, rail="devices")
def open_devices(effect: OpenDevices, emit: Emit, /) -> None:
    mic, headphones = effect.mic, effect.headphones
    if mic.endswith(":broken") or (headphones or "").endswith(":broken"):
        emit(DevicesFailed(effect, "mock device broken"))
    else:
        emit(
            DevicesOpened(
                effect,
                DEFAULT if mic == "default" else mic,
                DEFAULT if headphones == "default" else headphones,
            )
        )
