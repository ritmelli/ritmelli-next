from ritmelli.storage.legacy.pedal import values


def test_the_voice_and_the_pitch_of_v0_7_0_take_the_names_of_the_new_line() -> None:
    assert values({"voz": "high", "falante_hz": 112.4}) == {
        "voice.pedal_voice": "high",
        "voice.speaker_hz": 112.4,
    }


def test_a_voice_that_is_not_text_is_left_out() -> None:
    assert values({"voz": 2, "falante_hz": 112.4}) == {"voice.speaker_hz": 112.4}


def test_a_speaker_pitch_written_as_text_is_left_out() -> None:
    assert values({"voz": "high", "falante_hz": "112.4"}) == {
        "voice.pedal_voice": "high"
    }


def test_data_that_is_not_an_object_gives_nothing() -> None:
    assert values(["high", 112.4]) == {}
