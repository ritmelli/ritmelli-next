from ritmelli.features.playback.waveform import Waveform
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import Resolve
from ritmelli.storage.effects import FindAudio
from ritmelli.testing import run


def test_a_record_of_the_shelf_finds_its_file_in_the_lane_of_the_waveform() -> None:
    asked = FindAudio("r1", lane="playback.waveform")
    assert run(State(), Waveform("shelf:r1")) == Outcome(State(), reply_on=asked)


def test_another_track_resolves_its_stream_in_the_lane_of_the_waveform() -> None:
    asked = Resolve("youtube:dQw4w9WgXcQ", lane="playback.waveform")
    assert run(State(), Waveform("youtube:dQw4w9WgXcQ")) == Outcome(
        State(), reply_on=asked
    )
