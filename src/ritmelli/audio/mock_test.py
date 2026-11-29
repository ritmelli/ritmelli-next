from ritmelli.audio.effects import SetMusicGain
from ritmelli.audio.mock import gains, set_music_gain
from ritmelli.kernel import Event


def test_the_mock_keeps_the_music_gain_and_emits_nothing() -> None:
    events: list[Event] = []
    set_music_gain(SetMusicGain(0.7), events.append)
    assert (gains, events) == ({"music": 0.7}, [])
