from ritmelli.audio.effects import ReadPosition
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.window.shutdown import Shutdown
from ritmelli.features.window.state import WindowState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.window.effects import CloseWindow
from ritmelli.testing import run


def test_the_shutdown_marks_the_app_closing_and_closes_the_window() -> None:
    assert run(WindowState(welcome_seen=True), Shutdown()) == Outcome(
        State().put(WindowState(welcome_seen=True, closing=True)),
        effects=(CloseWindow(),),
    )
    ended = PlaybackState(Track("shelf:r1", "One"), "ended")
    assert run(ended, Shutdown()).effects == (CloseWindow(),)


def test_a_record_that_plays_has_its_second_read_before_the_window_closes() -> None:
    deck = PlaybackState(Track("shelf:r1", "One"), "playing")
    assert run(State().put(deck), Shutdown()) == Outcome(
        State().put(deck).put(WindowState(closing=True)),
        reply_on=ReadPosition("shelf:r1"),
    )
