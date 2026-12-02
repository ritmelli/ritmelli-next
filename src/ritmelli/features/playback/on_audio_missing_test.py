from ritmelli.features.playback.on_audio_missing import audio_missing
from ritmelli.kernel import Outcome, Rejected, State
from ritmelli.storage.effects import AudioMissing, FindAudio


def test_a_record_with_no_audio_file_has_no_waveform() -> None:
    refused = Rejected("playback.no_audio_file")
    assert audio_missing(State(), AudioMissing(FindAudio("r1"))) == Outcome(
        State(), rejected=refused
    )
