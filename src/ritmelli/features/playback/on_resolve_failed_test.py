from ritmelli.features.playback.on_resolve_failed import resolve_failed
from ritmelli.kernel import Outcome, Rejected, State
from ritmelli.sources.effects import Resolve, ResolveFailed


def test_a_refused_stream_refuses_the_waveform_with_its_reason() -> None:
    failed = ResolveFailed(Resolve("youtube:dQw4w9WgXcQ"), "Video unavailable")
    refused = Rejected("playback.no_waveform", detail="Video unavailable")
    assert resolve_failed(State(), failed) == Outcome(State(), rejected=refused)
