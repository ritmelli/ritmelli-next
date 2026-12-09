from ritmelli.features.autoplay.ops.next_hour import left_to_add
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.kernel import State
from ritmelli.sources.effects import Hit, Similar

CAND = Similar(Hit("youtube:cand0000001", "Cand", 200.0, "Artist", None), "song")


def test_a_similar_entry_gets_the_seed_title_from_autoplay_state() -> None:
    seeded = State().put(AutoplayState(found=(CAND,), seed_title="Song A"))
    unseeded = State().put(AutoplayState(found=(CAND,)))
    assert [left_to_add(each)[0].seed_title for each in (seeded, unseeded)] == [
        "Song A",
        None,
    ]
