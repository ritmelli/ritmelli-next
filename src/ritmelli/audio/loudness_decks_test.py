import pytest

from ritmelli.audio import run
from ritmelli.audio.a_to_b_test import Gate, Told
from ritmelli.audio.effects import (
    DropTransition,
    GainAimed,
    LoadDeck,
    LoudnessMeasured,
    PrepareTransition,
)
from ritmelli.audio.feeder import Feed, Feeder
from ritmelli.audio.feeder_test import Tape, feeding, opener
from ritmelli.audio.lap_test import no_dll
from ritmelli.audio.loudness.meter_test import tone
from ritmelli.audio.loudness_level_test import Measures
from ritmelli.audio.run_test import detached as detached
from ritmelli.audio.sound import Sound
from ritmelli.audio.sound_test import Realtime, drawer


def test_a_record_read_whole_on_the_next_deck_starts_whole_on_the_deck_on_air(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    decks: list[Measures] = []

    def deck(capacity: int) -> Measures:
        decks.append(Measures(capacity))
        return decks[-1]

    monkeypatch.setattr("ritmelli.audio.sound.Deck", deck)
    told, quiet = Told(), Tape(tone(1.0, 0.01), None)
    tapes = opener(Tape(tone(1.0, 0.5), None), quiet)
    sound = Sound(
        lambda: None,
        no_dll,
        tapes,
        drawer(),
        12000,
        Realtime(),
        run.on_event,
        None,
        None,
    )
    run.attach(sound, told, lambda _stream, _done: lambda: None)
    prepared = LoadDeck("https://n", 0.0, False, None, "youtube:n")
    load = LoadDeck("https://n?again", 0.0, False, None, "youtube:n")
    sound.start()
    try:
        run.prepare_transition(PrepareTransition(prepared), told)
        assert decks[1].whole.wait(1)
        run.drop_transition(DropTransition(), told)
        run.load_deck(load, told)
        assert told.wait(GainAimed) and quiet.closed.wait(1)
    finally:
        sound.stop()
    [(_, lufs, gain, whole)] = decks[1].measures
    assert (whole, decks[0].measures) == (True, [(0, lufs, gain, True)])
    aimed = [said for said in told if isinstance(said, LoudnessMeasured | GainAimed)]
    assert aimed == [LoudnessMeasured(load, lufs), GainAimed(load, gain)]


def test_after_a_whole_measure_on_one_deck_a_guess_on_the_other_is_dropped() -> None:
    measures: dict[str, tuple[float, bool]] = {}
    near, far = Measures(3100), Measures(3100)
    held, loud = Gate(tone(9.0, 0.01), 1), Tape(tone(1.0, 0.5), None)
    again = Tape(tone(1.0, 0.01), None)
    first = Feeder(near, opener(held), 3100, 3100, measures)
    second = Feeder(far, opener(loud, again), 3100, 3100, measures)
    near.switch(1, 0.0)
    far.switch(1, 0.0)
    with feeding(first), feeding(second):
        first.ask(Feed(1, "https://a", 0.0, True, False, "youtube:a"))
        assert held.allow(1)
        second.ask(Feed(1, "https://a?again", 0.0, True, False, "youtube:a"))
        assert loud.closed.wait(1) and held.allow(850)
        far.switch(2, 0.0)
        second.ask(Feed(2, "https://a", 0.0, True, False, "youtube:a"))
        assert again.closed.wait(1) and held.allow(901) and held.closed.wait(1)
    [(_, lufs, gain, _), *started] = far.measures
    assert started == [(0, lufs, gain, True)]
    assert [(blocks, whole) for blocks, _, _, whole in near.measures] == [(900, True)]
