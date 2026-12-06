from ritmelli.features.playback.on_resolve_failed import resolve_failed
from ritmelli.kernel import Outcome, Rejected, State
from ritmelli.sources.effects import Resolve, ResolveFailed


def test_a_refused_stream_refuses_the_waveform_with_its_reason() -> None:
    failed = ResolveFailed(Resolve("youtube:dQw4w9WgXcQ"), "Video unavailable")
    refused = Rejected("playback.no_waveform", detail="Video unavailable")
    assert resolve_failed(State(), failed) == Outcome(State(), rejected=refused)


def test_a_failed_try_with_another_left_keeps_the_waveform_waiting_on_it() -> None:
    first = Resolve("youtube:dQw4w9WgXcQ", lane="playback.waveform")
    again = Resolve(first.ref, 2, 15.0, lane=first.lane)
    tried = ResolveFailed(first, "the youtube source quit without an answer", again)
    assert resolve_failed(State(), tried) == Outcome(State(), reply_on=again)
