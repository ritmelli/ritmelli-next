from ritmelli.audio import run
from ritmelli.audio.effects import AdoptDeck, DeckEnded, LoadDeck, LoudnessMeasured
from ritmelli.audio.messages import Ended, Failed, Measured, Started
from ritmelli.audio.run_test import attached
from ritmelli.audio.run_test import detached as detached

A = LoadDeck("https://a", 0.0, False, None)
B = LoadDeck("https://b", 0.0, False, None)


def test_the_adopted_load_ends_and_is_measured_with_the_adopt_until_a_load() -> None:
    _, posted = attached()
    run.load_deck(A, posted.append)
    run.adopt_deck(adopt := AdoptDeck(), posted.append)
    run.on_event(Measured(token=1, lufs=-14.0, whole=True))
    run.on_event(Ended(token=1, frame=960, seconds=2.0))
    run.load_deck(B, posted.append)
    run.on_event(Ended(token=1, frame=1440, seconds=3.0))
    assert posted == [LoudnessMeasured(adopt, -14.0), DeckEnded(adopt, 960, 2.0)]


def test_the_adopted_load_lets_out_no_start_and_no_failure() -> None:
    _, posted = attached()
    run.load_deck(A, posted.append)
    run.adopt_deck(AdoptDeck(), posted.append)
    run.on_event(Started(token=1, frame=480, seconds=0.0))
    run.on_event(Failed(token=1, reason="late"))
    assert posted == []
