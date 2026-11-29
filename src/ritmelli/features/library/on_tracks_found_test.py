from ritmelli.features.library.on_tracks_found import Found, tracks_found
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import Hit, SearchTracks, TracksFound


def test_the_hits_that_came_are_the_reply() -> None:
    one = Hit("mock:one", "One", 180.0, "Mock", None)
    found = TracksFound(SearchTracks("one", 8, 0), (one,))
    assert tracks_found(State(), found) == Outcome(State(), result=Found((one,)))
