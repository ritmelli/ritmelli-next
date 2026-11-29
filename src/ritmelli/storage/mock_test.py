from ritmelli.kernel import Event
from ritmelli.storage.effects import SaveSettings
from ritmelli.storage.mock import save_settings, saved


def test_the_mock_keeps_the_value_by_its_name_and_emits_nothing() -> None:
    events: list[Event] = []
    save_settings(SaveSettings("volume", 0.7), events.append)
    assert (saved, events) == ({"volume": 0.7}, [])
