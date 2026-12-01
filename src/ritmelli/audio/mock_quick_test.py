from ritmelli.audio.effects import (
    PlayQuickSound,
    QuickSoundEnded,
    SilenceQuickSounds,
)
from ritmelli.audio.mock import play_quick_sound, sent, silence_quick_sounds
from ritmelli.kernel import Event


def test_a_quick_sound_of_memory_plays_on_with_no_end() -> None:
    sound = PlayQuickSound("memory:shelf:r2", 15.0, "shelf:r2")
    events: list[Event] = []
    play_quick_sound(sound, events.append)
    assert (sent[-1:], events) == ([sound], [])


def test_a_quick_sound_whose_stream_ends_gives_its_tag_back_at_once() -> None:
    sound = PlayQuickSound("memory:shelf:quick:ends", 120.0, "shelf:quick:ends")
    events: list[Event] = []
    play_quick_sound(sound, events.append)
    assert (sent[-1:], events) == ([sound], [QuickSoundEnded(sound)])


def test_the_mock_keeps_each_silence_and_emits_nothing() -> None:
    events: list[Event] = []
    silence_quick_sounds(SilenceQuickSounds(), events.append)
    assert (sent[-1:], events) == ([SilenceQuickSounds()], [])
