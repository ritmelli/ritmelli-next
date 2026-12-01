from ritmelli.audio import run
from ritmelli.audio.effects import (
    FilterReaderBack,
    FilterReaderLost,
    MicRateChanged,
    SendVoicePreset,
    VoicePresetTaken,
)
from ritmelli.audio.messages import MicRate, Preset, PresetTaken, ReadersChanged
from ritmelli.audio.run_test import attached
from ritmelli.audio.run_test import detached as detached


def test_a_preset_goes_to_the_sound_and_only_the_newest_comes_back_taken() -> None:
    sound, posted = attached()
    run.on_event(PresetTaken(token=9, error=0))
    old, new = SendVoicePreset(b"\x01"), SendVoicePreset(b"")
    run.send_voice_preset(old, posted.append)
    run.send_voice_preset(new, posted.append)
    run.on_event(PresetTaken(token=1, error=0))
    run.on_event(PresetTaken(token=2, error=3))
    assert sound.calls == [Preset(token=1, data=b"\x01"), Preset(token=2, data=b"")]
    (event,) = posted
    assert isinstance(event, VoicePresetTaken)
    assert event.of is new and event.error == 3


def test_the_mic_rate_comes_back_as_mic_rate_changed() -> None:
    _, posted = attached()
    run.on_event(MicRate(hz=44100))
    assert posted == [MicRateChanged(hz=44100)]


def test_the_filter_reader_is_lost_at_0_readers_and_back_past_0() -> None:
    _, posted = attached()
    for count in (1, 2, 0, 3, 0):
        run.on_event(ReadersChanged(count=count))
    assert posted == [
        FilterReaderBack(),
        FilterReaderLost(),
        FilterReaderBack(),
        FilterReaderLost(),
    ]
