from ritmelli.features.library.state import Download, LibraryState
from ritmelli.features.playback.ops.started import NowPlaying
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.on_resolve_failed import resolve_failed
from ritmelli.kernel import Message, Outcome, Rejected, State
from ritmelli.sources.effects import Resolve, ResolveFailed


def test_an_entry_whose_stream_was_refused_stays_out_and_the_deck_says_why() -> None:
    deck = State().put(PlaybackState(Track("mock:refuse", "Refuse")))
    event = ResolveFailed(Resolve("mock:refuse"), "mock refused")
    why = {"title": "Refuse", "detail": "mock refused"}
    text = 'Couldn\'t play "Refuse" (mock refused).'
    assert resolve_failed(deck, event) == Outcome(
        State().put(PlaybackState(error=Message("queue.play_failed", why, text))),
        rejected=Rejected("queue.play_failed", **why),
    )


def test_a_failure_that_finds_no_track_on_the_deck_drops() -> None:
    empty = State().put(PlaybackState())
    event = ResolveFailed(Resolve("mock:refuse"), "mock refused")
    assert resolve_failed(empty, event) == Outcome(empty)


def test_a_refused_address_of_a_video_that_still_downloads_waits_for_its_file() -> None:
    two = "youtube:bbbbbbbbbbb"
    running = Download(two, "download", "Two", "running", 0.5, None, None, True, 0.0)
    deck = PlaybackState(Track(two, "Two"), "loading", starting=True)
    start = State().put(LibraryState(downloads=(running,))).put(deck)
    refused = ResolveFailed(Resolve(two, lane="deck.load"), "Sign in to confirm")
    assert resolve_failed(start, refused) == Outcome(
        start, result=NowPlaying(two, "Two")
    )
