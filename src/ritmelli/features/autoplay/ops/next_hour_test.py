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


def test_a_similar_entry_gets_the_seed_title_from_a_deleted_or_shelved_deck_track() -> (
    None
):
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
        State()
        .put(AutoplayState(found=(CANDIDATE,), last_similar=SIM))
        .put(QueueState(items=(old,)))
    )
    cases = (deleted, shelved_link, unseeded)
    assert [left_to_add(each)[0].seed_title for each in cases] == [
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
    other = Record("r0", "Other", 200.0, "other000000", None, None, "")
    record = Record("r1", "Song A", 200.0, "seed0000000", None, None, "")
    from_shelf = (
        State()
        .put(FOUND)
        .put(LibraryState(shelf=(other, record)))
        .put(QueueState(played=(SEED,)))
    )
    queued = (
        Entry("q1", "mock:mine", "Mine"),
        Entry("q2", SIM, "Sim 1", similar=True, seed_title="Song A"),
    )
    from_similar = State().put(FOUND).put(QueueState(items=queued))
    bridge = Record("sim1", "Sim 1", 200.0, "sim00000001", None, None, "")
    from_played_over_shelf = (
        State()
        .put(
            AutoplayState(
                found=(CANDIDATE,), found_of=SIM, last_similar="youtube:sim00000002"
            )
        )
        .put(LibraryState(shelf=(bridge,)))
        .put(PlaybackState(Track("shelf:local", "Local"), "playing"))
        .put(
            QueueState(
                history=(
                    Track(
                        "youtube:sim00000002",
                        "Sim 2",
                        similar=True,
                        seed_title="Song A",
                    ),
                ),
                played=(SIM,),
            )
        )
    )
    from_deleted_seed = (
        State()
        .put(FOUND)
        .put(
            PlaybackState(
                Track(SIM, "Sim 1", similar=True, seed_title="Song A"), "playing"
            )
        )
    )
    from_shelf_over_played = (
        State()
        .put(FOUND)
        .put(LibraryState(shelf=(record,)))
        .put(
            PlaybackState(
                Track(SIM, "Sim 1", similar=True, seed_title="Old"), "playing"
            )
        )
    )
    from_replayed_shelf = (
        State()
        .put(FOUND)
        .put(LibraryState(shelf=(record,)))
        .put(
            PlaybackState(
                Track(SIM, "Sim 1", similar=True, seed_title="Old"), "playing"
            )
        )
        .put(
            QueueState(
                history=(Track("youtube:earl0000000", "Old"),),
                played=(SEED,),
            )
        )
    )
    cases = (
        from_history,
        from_queue,
        earlier_sim,
        from_shelf,
        from_similar,
        from_played_over_shelf,
        from_deleted_seed,
        from_shelf_over_played,
        from_replayed_shelf,
    )
    assert [left_to_add(each)[0].seed_title for each in cases] == [
        "Song A",
        "Song A",
        "Song A",
        "Song A",
        "Song A",
        "Song A",
        "Song A",
        "Song A",
        "Song A",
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
    previous_past_seed = (
        State()
        .put(rolled)
        .put(PlaybackState(Track("youtube:songx000000", "Song X"), "playing"))
        .put(
            QueueState(
                items=(
                    Entry(
                        "q1",
                        "youtube:sim00000002",
                        "Sim 2",
                        similar=True,
                        seed_title="Song A",
                    ),
                )
            )
        )
    )
    saved_sim = Record("sim1", "Sim 1", 200.0, "sim00000001", None, None, "")
    saved_sim_no_seed = State().put(rolled).put(LibraryState(shelf=(saved_sim,)))
    cases = (
        chosen_over_old,
        sim_over_earlier,
        past_local,
        previous_past_seed,
        saved_sim_no_seed,
    )
    assert [left_to_add(each)[0].seed_title for each in cases] == [
        "Mine",
        "Song A",
        "Song A",
        "Song A",
        None,
    ]
