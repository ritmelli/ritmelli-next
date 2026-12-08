from ritmelli.features.autoplay.ops.next_hour import left_to_add
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State
from ritmelli.sources.effects import Hit, Similar

SEED = "youtube:seed0000000"
SIM = "youtube:sim00000001"
CANDIDATE = Similar(Hit("youtube:cand0000001", "Cand", 200.0, "Artist", None), "song")
FOUND = AutoplayState(found=(CANDIDATE,), found_of=SEED)


def test_a_similar_entry_gets_the_seed_title_from_the_deck_or_a_deleted_record() -> (
    None
):
    on_deck = State().put(FOUND).put(PlaybackState(Track(SEED, "Song A"), "playing"))
    deleted = (
        State()
        .put(FOUND)
        .put(
            PlaybackState(Track("shelf:r1", "Deleted", video="seed0000000"), "playing")
        )
    )
    record = Record("r1", "Shelf Name", 200.0, "seed0000000", None, None, "")
    shelved_link = (
        State()
        .put(FOUND)
        .put(LibraryState(shelf=(record,)))
        .put(
            PlaybackState(
                Track("shelf:r1", "Shelved", video="https://example.com/v"), "playing"
            )
        )
    )
    old = Entry("q1", "mock:x", "X", similar=True, seed_title="Old")
    unseeded = (
        State().put(AutoplayState(found=(CANDIDATE,))).put(QueueState(items=(old,)))
    )
    cases = (on_deck, deleted, shelved_link, unseeded)
    assert [left_to_add(each)[0].seed_title for each in cases] == [
        "Song A",
        "Deleted",
        "Shelved",
        None,
    ]


def test_a_similar_entry_finds_the_seed_title_in_history_queue_shelf_or_similar() -> (
    None
):
    history = (Track(SEED, "Old"), Track(SEED, "Song A"))
    from_history = State().put(FOUND).put(QueueState(history=history))
    from_queue = (
        State()
        .put(FOUND)
        .put(PlaybackState(Track("youtube:zero0000000", "Zero"), "playing"))
        .put(QueueState(items=(Entry("q1", SEED, "Song A"),)))
    )
    earlier_sim = (
        State()
        .put(
            AutoplayState(
                found=(CANDIDATE,), found_of=SIM, last_similar="youtube:sim00000002"
            )
        )
        .put(
            QueueState(
                history=(Track(SIM, "Sim 1", similar=True, seed_title="Song A"),)
            )
        )
    )
    record = Record("r1", "Song A", 200.0, "seed0000000", None, None, "")
    from_shelf = State().put(FOUND).put(LibraryState(shelf=(record,)))
    queued = (
        Entry("q1", "mock:mine", "Mine"),
        Entry("q2", SIM, "Sim 1", similar=True, seed_title="Song A"),
    )
    from_similar = State().put(FOUND).put(QueueState(items=queued))
    missing = State().put(FOUND)
    cases = (from_history, from_queue, earlier_sim, from_shelf, from_similar, missing)
    assert [left_to_add(each)[0].seed_title for each in cases] == [
        "Song A",
        "Song A",
        "Song A",
        "Song A",
        "Song A",
        None,
    ]


def test_a_rollover_to_the_last_similar_track_keeps_the_active_seed_title() -> None:
    rolled = AutoplayState(found=(CANDIDATE,), found_of=SIM, last_similar=SIM)
    chosen_over_old = (
        State()
        .put(rolled)
        .put(PlaybackState(Track(SEED, "Mine"), "playing"))
        .put(QueueState(history=(Track(SIM, "Sim 1", similar=True, seed_title="Old"),)))
    )
    sim_over_earlier = (
        State()
        .put(rolled)
        .put(
            PlaybackState(
                Track(SIM, "Sim 1", similar=True, seed_title="Song A"), "playing"
            )
        )
        .put(QueueState(history=(Track("youtube:zero0000000", "Zero"),)))
    )
    past_local = (
        State()
        .put(rolled)
        .put(PlaybackState(Track("shelf:local", "Local"), "playing"))
        .put(
            QueueState(
                history=(Track(SEED, "Song A"), Track(SIM, "Sim 1", similar=True))
            )
        )
    )
    no_seed = State().put(rolled)
    cases = (chosen_over_old, sim_over_earlier, past_local, no_seed)
    assert [left_to_add(each)[0].seed_title for each in cases] == [
        "Mine",
        "Song A",
        "Song A",
        None,
    ]
