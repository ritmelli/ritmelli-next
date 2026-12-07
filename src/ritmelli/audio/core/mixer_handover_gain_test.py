import math
from dataclasses import replace

import numpy as np

from ritmelli.audio.core.deck_test import block
from ritmelli.audio.core.mixer_handover_test import TwoDecks
from ritmelli.audio.messages import (
    BLOCK,
    RATE,
    AudioCommand,
    AutoGain,
    HandedOver,
    Load,
    Measured,
    SpliceDone,
    Started,
    StartTransition,
)

ARM = StartTransition(2, 0, 1, 8, 2, 0, 30.0, -6.0, 1, 1, 9)
PLANNED = 10 ** (-6 / 20)


def handed_over(
    *commands: AudioCommand,
    whole: bool = False,
    planned: float = PLANNED,
    in_db: float = -6.0,
) -> TwoDecks:
    rig = TwoDecks(*commands, Load(1, 0, 1, 0.0), replace(ARM, in_db=in_db))
    rig.write((0.375, 29.98))
    rig.splice.gains[1] = planned
    rig.decks[1].measured(2, -20.0, -3.0, whole)
    rig.mixer.render()
    rig.put(0, 0.125)
    rig.put(1, 0.25, 0.25, 0.25)
    assert rig.heard(2) == [0.125, 0.375]
    return rig


def db(rig: TwoDecks, blocks: int) -> list[float]:
    return [round(20 * math.log10(v / 0.25), 4) for v in rig.heard(blocks)]


def test_the_next_deck_goes_on_at_the_gain_of_the_splice_then_ramps() -> None:
    rig = handed_over()
    rig.decks[1].measured(2, -29.0, -12.0, False)
    assert db(rig, 2) == [-5.94, -6.0]
    handed = HandedOver(2, 2 * BLOCK, 29.98, BLOCK / RATE)
    done = SpliceDone(2, 3 * BLOCK, 30.0, True)
    guess, measured = Measured(8, -20.0, False), Measured(8, -29.0, False)
    assert list(rig.outbox) == [Started(1, BLOCK, 0.0), handed, guess, done, measured]


def test_a_whole_measure_before_the_arm_goes_out_at_the_handover_and_holds() -> None:
    rig = handed_over(whole=True)
    rig.decks[1].measured(2, -2.0, -12.0, False)
    assert db(rig, 2) == [-5.94, -5.88]
    handed = HandedOver(2, 2 * BLOCK, 29.98, BLOCK / RATE)
    done = SpliceDone(2, 3 * BLOCK, 30.0, True)
    whole, guess = Measured(8, -20.0, True), Measured(8, -2.0, False)
    assert list(rig.outbox) == [Started(1, BLOCK, 0.0), handed, whole, done, guess]


def test_with_auto_gain_off_it_goes_on_at_0_db_then_ramps_to_its_measure() -> None:
    rig = handed_over(AutoGain(False), planned=1.0, in_db=0.0)
    rig.inbox.append(AutoGain(True))
    assert db(rig, 2) == [0, -0.06]


def test_a_measure_of_each_deck_in_the_splice_ramps_its_own_part() -> None:
    rig = TwoDecks(Load(1, 0, 1, 0.0), ARM)
    rig.write(*[(0.375, 29.98)] * 4)
    rig.splice.write_outgoing(np.stack([block(0.25)] * 4), (1.0, PLANNED))
    rig.decks[0].measured(1, -5.0, -6.0, False)
    rig.mixer.render()
    rig.put(0, 0.125)
    rig.heard(2)
    rig.decks[0].measured(1, -11.0, 0.0, True)
    rig.decks[1].measured(2, -23.0, -12.0, True)
    step = 10 ** (6 * BLOCK / RATE / 20)
    moved = [round(0.25 * PLANNED * step**n + 0.125 / step**n, 6) for n in range(3)]
    assert [round(heard, 6) for heard in rig.heard(3)] == moved


def test_a_guess_between_the_arm_and_the_handover_is_said_again_after_it() -> None:
    rig = TwoDecks(Load(1, 0, 1, 0.0), ARM)
    rig.write((0.375, 29.98))
    rig.mixer.render()
    rig.decks[1].measured(2, -20.0, -3.0, False)
    rig.put(0, 0.125)
    rig.heard(2)
    guess = Measured(8, -20.0, False)
    handed = HandedOver(2, 2 * BLOCK, 29.98, BLOCK / RATE)
    assert list(rig.outbox) == [Started(1, BLOCK, 0.0), guess, handed, guess]
