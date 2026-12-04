import pytest

from ritmelli.audio import run
from ritmelli.audio.effects import (
    FilterReaderBack,
    FilterReaderLost,
    MicRateChanged,
    SendVoicePreset,
    VoiceByAppFailed,
    VoicePresetTaken,
)
from ritmelli.audio.messages import (
    ChainFailed,
    MicRate,
    Preset,
    PresetTaken,
    ReadersChanged,
)
from ritmelli.audio.run_test import attached
from ritmelli.audio.run_test import detached as detached


def test_a_preset_goes_to_the_sound_and_only_the_newest_comes_back_taken() -> None:
    sound, posted = attached()
    run.on_event(PresetTaken(token=9, error=0, by_app="none"))
    old, new = SendVoicePreset(b"\x01", b"\x02"), SendVoicePreset(b"", b"")
    run.send_voice_preset(old, posted.append)
    run.send_voice_preset(new, posted.append)
    run.on_event(PresetTaken(token=1, error=0, by_app="none"))
    run.on_event(PresetTaken(token=2, error=3, by_app="missing"))
    assert sound.calls == [Preset(1, b"\x01", b"\x02"), Preset(2, b"", b"")]
    (event,) = posted
    assert isinstance(event, VoicePresetTaken)
    assert (event.of, event.error, event.by_app) == (new, 3, "missing")


def test_the_mic_rate_comes_back_as_mic_rate_changed() -> None:
    _, posted = attached()
    run.on_event(MicRate(hz=44100))
    assert posted == [MicRateChanged(hz=44100)]


def test_the_filter_reader_is_lost_at_0_readers_and_back_past_0() -> None:
    _, posted = attached()
    for count in (1, 2, 1, 0):
        run.on_event(ReadersChanged(count=count))
    assert posted == [FilterReaderBack(), FilterReaderLost()]


def test_a_chain_that_failed_goes_to_the_log_and_comes_back_as_voice_by_app_failed(
    capsys: pytest.CaptureFixture[str],
) -> None:
    _, posted = attached()
    run.on_event(ChainFailed())
    assert posted == [VoiceByAppFailed()]
    assert capsys.readouterr().err == (
        "voice effect off: voz.dll gave a non-finite sample\n"
    )
