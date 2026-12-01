from ritmelli.kernel.codec import Json
from ritmelli.storage.legacy.config import values


def test_the_eleven_keys_of_v0_7_0_take_the_names_of_the_new_line() -> None:
    old: Json = {
        "mic": "Microphone (fixture)",
        "monitor": "",
        "vol": 0.7,
        "mon_vol": 0.5,
        "monitor_on": False,
        "voice_mon_vol": 0.9,
        "auto": False,
        "volume_auto": False,
        "boas_vindas": True,
        "metricas": True,
        "metricas_texto": 2,
    }
    assert values(old) == {
        "devices.chosen_mic": "Microphone (fixture)",
        "devices.chosen_headphones": "",
        "mix.volume": 0.7,
        "mix.monitor_volume": 0.5,
        "mix.monitor": False,
        "voice.monitor_volume": 0.9,
        "autoplay.on": False,
        "mix.auto_level": False,
        "window.welcome_seen": True,
        "telemetry.choice": "on",
        "telemetry.text_version": "2",
    }


def test_the_nine_keys_of_v0_4_1_take_their_names_and_text_version_1() -> None:
    old: Json = {
        "mic": "default",
        "monitor": "Headphones (fixture)",
        "vol": 0.6,
        "mon_vol": 0.6,
        "monitor_on": True,
        "voice_mon_vol": 0.8,
        "auto": True,
        "boas_vindas": True,
        "metricas": True,
    }
    assert values(old) == {
        "devices.chosen_mic": "default",
        "devices.chosen_headphones": "Headphones (fixture)",
        "mix.volume": 0.6,
        "mix.monitor_volume": 0.6,
        "mix.monitor": True,
        "voice.monitor_volume": 0.8,
        "autoplay.on": True,
        "window.welcome_seen": True,
        "telemetry.choice": "on",
        "telemetry.text_version": "1",
    }


def test_a_volume_is_cut_to_0_to_1_and_a_value_of_another_type_is_left_out() -> None:
    old: list[Json] = [
        {"vol": 5, "mon_vol": -1},
        {"vol": "alto", "monitor_on": 1, "mic": 123},
        {"vol": True},
    ]
    read = [values(config) for config in old]
    assert read == [{"mix.volume": 1.0, "mix.monitor_volume": 0.0}, {}, {}]


def test_a_choice_takes_its_text_version_from_a_whole_number_of_1_or_more() -> None:
    texts: list[Json] = [0, True, 3]
    read = [values({"metricas": False, "metricas_texto": text}) for text in texts]
    assert read == [
        {"telemetry.choice": "off", "telemetry.text_version": version}
        for version in ("1", "1", "3")
    ]


def test_a_text_version_with_no_choice_and_the_keys_v0_7_0_drops_are_left_out() -> None:
    old: Json = {
        "metricas_texto": 2,
        "lan_token": "fixture-token",
        "out": "fixture-cable",
        "mic_vol": 0.5,
    }
    assert values(old) == {}


def test_data_that_is_not_an_object_gives_none() -> None:
    assert values(["vol", 0.7]) is None
