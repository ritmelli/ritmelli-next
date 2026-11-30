from ritmelli.audio.effects import StopDeck
from ritmelli.features.playback.ops.stopped import stopped
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import State


def test_stopped_takes_the_track_off_the_deck_and_stops_it_in_its_lane() -> None:
    playing = State().put(PlaybackState(Track("mock:one", "One"), "playing"))
    assert stopped(playing) == (
        State().put(PlaybackState()),
        StopDeck(lane="deck.load"),
    )
