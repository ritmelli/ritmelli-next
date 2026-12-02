from ritmelli.audio.effects import DrawWaveform
from ritmelli.features.playback.on_resolved import resolved
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import Resolve, Resolved


def test_a_resolved_stream_draws_its_waveform_in_the_lane_of_the_waveform() -> None:
    found = Resolved(Resolve("youtube:dQw4w9WgXcQ"), "https://a")
    draw = DrawWaveform("https://a", lane="playback.waveform")
    assert resolved(State(), found) == Outcome(State(), reply_on=draw)
