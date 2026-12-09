from ritmelli.features.playback.ops.waveform_key import waveform_key
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State

LINK = "youtube:https://www.youtube.com/live/abcdefghijk?si=x"
OTHER = "youtube:https://www.youtube.com/live/other000001?si=y"


def test_the_deck_track_gives_its_youtube_video_id_for_a_link() -> None:
    on_air = Track(LINK, "Live", video="abcdefghijk")
    other = Track(OTHER, "Other", video="other000001")
    assert waveform_key(State().put(PlaybackState(on_air)), LINK) == (
        "youtube:abcdefghijk"
    )
    assert waveform_key(State().put(PlaybackState(other)), LINK) == LINK


def test_a_queued_entry_gives_its_youtube_video_id_for_a_link() -> None:
    entry = Entry("q1", LINK, "Live", video="abcdefghijk")
    state = State().put(QueueState(items=(entry,)))
    assert waveform_key(state, LINK) == "youtube:abcdefghijk"


def test_the_newest_matching_history_track_gives_its_youtube_video_id() -> None:
    older = Track(LINK, "Old", video="old00000001")
    newer = Track(LINK, "New", video="new00000002")
    state = State().put(QueueState(history=(older, newer)))
    assert waveform_key(state, LINK) == "youtube:new00000002"


def test_an_unresolved_video_falls_through_to_a_resolved_one() -> None:
    unresolved = Track(LINK, "Live", video="https://www.youtube.com/live/x")
    resolved = Entry("q1", LINK, "Live", video="abcdefghijk")
    state = State().put(PlaybackState(unresolved)).put(QueueState(items=(resolved,)))
    assert waveform_key(state, LINK) == "youtube:abcdefghijk"


def test_a_ref_missing_from_the_state_stays_as_given() -> None:
    assert waveform_key(State(), "youtube:dQw4w9WgXcQ") == "youtube:dQw4w9WgXcQ"
    assert waveform_key(State(), LINK) == LINK
