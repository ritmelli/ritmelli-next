import json
from dataclasses import replace

from ritmelli.features.voice.pedal_voice import PedalVoice
from ritmelli.features.voice.state import Pedal, VoiceState
from ritmelli.kernel import Outcome, Rejected, State
from ritmelli.ports.voice_changer.effects import StartVoiceChanger, StopVoiceChanger
from ritmelli.storage.effects import SaveSettings
from ritmelli.testing import run

SENT = PedalVoice(**json.loads(json.dumps(PedalVoice.EXAMPLE)))
VOICES = ("deep", "high")
STOP = StopVoiceChanger(lane="voice.changer")


def test_with_no_pedal_or_a_voice_the_pedal_does_not_have_it_refuses() -> None:
    bare = State().put(VoiceState())
    pedal = State().put(VoiceState(pedal=Pedal(VOICES)))
    assert run(bare, SENT) == Outcome(bare, rejected=Rejected("voice.no_pedal"))
    assert run(pedal, PedalVoice("nope")) == Outcome(
        pedal, rejected=Rejected("voice.no_voice", name="nope")
    )


def test_another_voice_is_saved_and_with_the_pedal_on_starts_with_the_speaker_pitch() -> (
    None
):
    off = VoiceState(pedal=Pedal(VOICES), pedal_voice="deep", speaker_hz=110.0)
    on = replace(off, effect="voice-changer", pedal=Pedal(VOICES, "ready"))
    saved = SaveSettings("voice.pedal_voice", "high")
    assert run(off, PedalVoice("high")) == Outcome(
        State().put(replace(off, pedal_voice="high")), effects=(saved,)
    )
    assert run(on, PedalVoice("high")) == Outcome(
        State().put(replace(on, pedal=Pedal(VOICES), pedal_voice="high")),
        effects=(saved, STOP, StartVoiceChanger("high", 110.0, lane="voice.changer")),
    )


def test_the_voice_already_chosen_measures_the_speaker_pitch_again() -> None:
    off = VoiceState(pedal=Pedal(VOICES), speaker_hz=110.0)
    on = replace(off, effect="voice-changer", pedal_voice="high")
    assert run(off, SENT) == Outcome(State().put(replace(off, speaker_hz=None)))
    assert run(on, PedalVoice("high")) == Outcome(
        State().put(replace(on, pedal=Pedal(VOICES, "say"), speaker_hz=None)),
        effects=(STOP, StartVoiceChanger("high", None, lane="voice.changer")),
    )
