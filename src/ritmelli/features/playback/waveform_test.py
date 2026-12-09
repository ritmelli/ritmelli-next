from ritmelli.audio.effects import DrawWaveform
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.playback.waveform import Waveform
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import FindAudio
from ritmelli.testing import run

LINK = "youtube:https://www.youtube.com/live/abcdefghijk?si=x"


def test_a_record_of_the_shelf_finds_its_file_in_the_lane_of_the_waveform() -> None:
    asked = FindAudio("r1", lane="playback.waveform")
    assert run(State(), Waveform("shelf:r1")) == Outcome(State(), reply_on=asked)


def test_a_stream_reads_its_kept_waveform_without_resolving() -> None:
    asked = DrawWaveform("youtube:dQw4w9WgXcQ", kept=True, lane="playback.waveform")
    assert run(State(), Waveform("youtube:dQw4w9WgXcQ")) == Outcome(
        State(), reply_on=asked
    )


def test_a_link_reads_its_kept_waveform_by_the_video_of_its_track() -> None:
    state = State().put(PlaybackState(Track(LINK, "Live", video="abcdefghijk")))
    asked = DrawWaveform("youtube:abcdefghijk", kept=True, lane="playback.waveform")
    assert run(state, Waveform(LINK)) == Outcome(state, reply_on=asked)
