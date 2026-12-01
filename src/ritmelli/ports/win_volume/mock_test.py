from ritmelli.kernel import Event
from ritmelli.ports.win_volume.effects import MicVolumeRead, SetMicVolume
from ritmelli.ports.win_volume.mock import levels, set_mic_volume


def test_the_mock_keeps_the_level_and_reads_the_same_level_back() -> None:
    events: list[Event] = []
    set_mic_volume(SetMicVolume(0.4), events.append)
    assert (levels[-1], events) == (0.4, [MicVolumeRead(0.4)])
