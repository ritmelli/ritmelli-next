from ritmelli.kernel import Emit, runs
from ritmelli.ports.win_volume.effects import MicVolumeRead, SetMicVolume

levels: list[float] = []


@runs(SetMicVolume, rail="devices")
def set_mic_volume(effect: SetMicVolume, emit: Emit, /) -> None:
    levels.append(effect.level)
    emit(MicVolumeRead(effect.level))
