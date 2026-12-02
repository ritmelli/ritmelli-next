from ritmelli.kernel import Outcome, Rejected, Result, State


def no_waveform(state: State, reason: str, /) -> Outcome[Result]:
    return Outcome(state, rejected=Rejected("playback.no_waveform", detail=reason))
