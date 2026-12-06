import pytest

from ritmelli.features.autoplay.on_similar_asked import similar_asked
from ritmelli.features.autoplay.state import AutoplayState, SimilarAsked, VideoTempo
from ritmelli.features.library.state import LibraryState, Record, Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.features.transition.state import NextChanged, TransitionState
from ritmelli.kernel import Outcome, State
from ritmelli.ports.clock.effects import Wait

LINK = "youtube:https://soundcloud.com/artist/track"
SITE = "youtube:1234567890"
TEMPO = Tempo(124.0, 126.0)
SAVED = Record("1234567890", "Track", 240.0, "1234567890", None, None, "", tempo=TEMPO)
SLOW_TEMPO = Tempo(100.0, 100.0)
NEAR_TEMPO = Tempo(125.0, 125.0)
SLOW = Entry("q1", "youtube:slowslow001", "Slow", 200.0, similar=True, tempo=SLOW_TEMPO)
NEAR = Entry("q2", "youtube:nearnear001", "Near", 200.0, similar=True, tempo=NEAR_TEMPO)
MEASURED = (VideoTempo(SLOW.ref, SLOW_TEMPO), VideoTempo(NEAR.ref, NEAR_TEMPO))
DECK = (
    State()
    .put(PlaybackState(Track(LINK, "Link", 240.0), "playing"))
    .put(TransitionState())
)
SHOWN = PlaybackState(Track(LINK, "Link", 240.0, tempo=TEMPO), "playing")
STARTED = SimilarAsked(new_track=True, track=LINK, video=SITE)


@pytest.mark.parametrize(
    ("on", "library", "analyzed"),
    [
        (False, LibraryState(shelf=(SAVED,)), MEASURED),
        (True, LibraryState(), (*MEASURED, VideoTempo(SITE, TEMPO))),
    ],
)
def test_a_link_takes_the_tempo_of_its_video_once_it_starts_and_the_queue_follows(
    on: bool, library: LibraryState, analyzed: tuple[VideoTempo, ...]
) -> None:
    start = DECK.put(library).put(QueueState(items=(SLOW, NEAR)))
    taken = (*analyzed, VideoTempo(LINK, TEMPO))
    after = AutoplayState(on=on, analyzed=taken, counted=LINK)
    ordered = start.put(QueueState(items=(NEAR, SLOW))).put(after).put(SHOWN)
    asked = similar_asked(start.put(AutoplayState(on=on, analyzed=analyzed)), STARTED)
    wait = Wait(31.0, lane="autoplay.settle")
    assert asked == Outcome(ordered, effects=(wait,), events=(NextChanged(),))


@pytest.mark.parametrize(
    ("library", "analyzed"),
    [
        (LibraryState(), MEASURED),
        (LibraryState(shelf=(SAVED,)), (VideoTempo(LINK, Tempo(90.0, 90.0)),)),
    ],
)
def test_a_link_with_its_own_tempo_or_a_video_with_none_keeps_the_tempos(
    library: LibraryState, analyzed: tuple[VideoTempo, ...]
) -> None:
    start = DECK.put(library).put(AutoplayState(analyzed=analyzed))
    assert similar_asked(start, STARTED).state[AutoplayState].analyzed == analyzed


def test_a_track_that_took_the_deck_before_the_start_was_read_takes_no_tempo() -> None:
    other = PlaybackState(Track("youtube:BBBBBBBBBBB", "B", 200.0), "loading")
    analyzed = (VideoTempo(SITE, TEMPO),)
    start = DECK.put(other).put(AutoplayState(analyzed=analyzed))
    done = similar_asked(start, STARTED).state
    assert (done[AutoplayState].analyzed, done[PlaybackState]) == (analyzed, other)


def test_a_link_with_a_failure_row_takes_the_tempo_of_its_video_in_that_row() -> None:
    failed = AutoplayState(analyzed=(VideoTempo(LINK, None),))
    once = similar_asked(DECK.put(LibraryState(shelf=(SAVED,))).put(failed), STARTED)
    twice = similar_asked(once.state, STARTED)
    row = (VideoTempo(LINK, TEMPO),)
    shown = (once.state[AutoplayState].analyzed, once.state[PlaybackState])
    assert (*shown, twice.state[AutoplayState].analyzed) == (row, SHOWN, row)
