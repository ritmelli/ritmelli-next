from ritmelli.audio.voice_changer.latency import latency_ms


def test_the_pedal_is_late_by_one_batch_and_the_future_the_model_sees() -> None:
    assert latency_ms() == 380.0
