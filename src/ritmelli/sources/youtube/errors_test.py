from ritmelli.sources.youtube import errors


def test_a_video_that_plays_for_nobody_is_the_fault_of_the_video() -> None:
    assert errors.video_error("ERROR: [youtube] abcdefghijk: Video unavailable")
    assert errors.video_error("Sign in to confirm your age")
    assert not errors.video_error("Requested format is not available")


def test_youtube_holding_back_the_home_ip_wins_over_the_video() -> None:
    held = "Video unavailable. This content isn't available, try again later"
    assert not errors.video_error(held)


def test_the_message_drops_the_tags_keeps_the_id_and_fits_the_screen() -> None:
    tagged = RuntimeError("ERROR: [youtube] abcdefghijk: Video unavailable")
    assert errors.message(tagged) == "abcdefghijk: Video unavailable"
    assert errors.message(RuntimeError("x" * 200)) == "x" * 160
    assert errors.message(ValueError("ERROR: ")) == "ValueError"
