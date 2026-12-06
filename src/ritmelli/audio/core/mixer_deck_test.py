from ritmelli.audio.core.mixer_test import Parts
from ritmelli.audio.messages import (
    BLOCK,
    Continue,
    Continued,
    DeckGain,
    Held,
    Hold,
    Jump,
    Load,
    Moved,
    MusicGain,
    Started,
)


def test_on_an_empty_deck_hold_continue_and_jump_answer_at_once_at_0() -> None:
    parts = Parts(Hold(1, 0), Continue(2, 0), Jump(3, 0, 1, 5.0))
    parts.mixer.render()
    assert list(parts.outbox) == [
        Held(1, 0, 0.0),
        Continued(2, 0, 0.0),
        Moved(3, 0, 0.0),
    ]


def test_a_hold_while_loading_keeps_the_first_block_until_continue() -> None:
    parts = Parts(MusicGain(1.0), Load(1, 0, 1, 7.0), Hold(2, 0))
    parts.mixer.render()
    parts.put(0.5)
    assert not parts.mixer.render().game.any()
    parts.inbox.append(Continue(3, 0))
    assert float(parts.mixer.render().game[-1, 0]) == 0.5
    assert list(parts.outbox) == [
        Held(2, 0, 7.0),
        Continued(3, 2 * BLOCK, 7.0),
        Started(1, 2 * BLOCK, 7.0),
    ]


def test_a_jump_marks_its_generation_once_the_deck_holds_a_whole_loudness() -> None:
    parts = Parts(Load(1, 0, 1, 0.0))
    parts.deck.measured(1, -40.0, 9.0, False)
    parts.mixer.render()
    parts.inbox.append(Jump(2, 0, 2, 16.0))
    parts.mixer.render()
    after_a_guess = parts.deck.whole_generation
    parts.deck.measured(2, -14.0, 3.0, True)
    parts.mixer.render()
    parts.inbox.append(Jump(3, 0, 3, 20.0))
    parts.mixer.render()
    after_a_whole_measure = parts.deck.whole_generation
    parts.inbox.extend([Load(4, 0, 4, 0.0), DeckGain(0, -3.0), Jump(5, 0, 5, 30.0)])
    parts.mixer.render()
    marks = (after_a_guess, after_a_whole_measure, parts.deck.whole_generation)
    assert marks == (None, 3, 5)
