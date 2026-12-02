from ritmelli.audio.effects import DrawWaveform, WaveformDrawn
from ritmelli.features.playback.on_waveform_drawn import Columns, waveform_drawn
from ritmelli.kernel import Outcome, State


def test_the_drawn_columns_are_the_reply() -> None:
    drawn = WaveformDrawn(DrawWaveform("memory:shelf:r1"), "AAEC")
    assert waveform_drawn(State(), drawn) == Outcome(State(), result=Columns("AAEC"))
