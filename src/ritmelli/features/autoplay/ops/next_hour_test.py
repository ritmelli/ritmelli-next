from ritmelli.features.autoplay.ops.next_hour import left_to_add
from ritmelli.features.autoplay.state import AutoplayState, VideoAlbumTrack
from ritmelli.features.library.state import LibraryState, Record
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import Entry, QueueState
from ritmelli.kernel import State
from ritmelli.sources.effects import AlbumTrack, Hit, Similar

SEED = "youtube:seed0000000"
SIM = "youtube:sim00000001"
SIM2 = "youtube:sim00000002"
SIM3 = "youtube:sim00000003"
CAND = Similar(Hit("youtube:cand0000001", "Cand", 200.0, "Artist", None), "song")
SIM2_HIT = Similar(Hit(SIM2, "Sim 2", 200.0, "Artist", None), "song")
FOUND = AutoplayState(found=(CAND, SIM2_HIT), found_of=SEED)


def _rec(rid: str, title: str, yid: str) -> Record:
    return Record(rid, title, 200.0, yid, None, None, "")


def _state(
    autoplay: AutoplayState,
    *,
    deck: Track | None = None,
    items: tuple[Entry, ...] = (),
    history: tuple[Track, ...] = (),
    played: tuple[str, ...] = (),
    shelf: tuple[Record, ...] = (),
) -> State:
    out = (
        State()
        .put(autoplay)
        .put(QueueState(items=items, history=history, played=played))
    )
    if deck is not None:
        out = out.put(PlaybackState(deck, "playing"))
    return out.put(LibraryState(shelf=shelf)) if shelf else out


def test_a_similar_entry_gets_the_seed_title_from_a_deleted_or_shelved_deck_track() -> (
    None
):
    deleted = _state(FOUND, deck=Track("shelf:r1", "Deleted", video="seed0000000"))
    shelved = _state(
        FOUND,
        deck=Track("shelf:r1", "Shelved", video="https://example.com/v"),
        shelf=(_rec("r1", "Shelf Name", "seed0000000"),),
    )
    old = Entry("q1", SIM2, "Sim 2", similar=True, seed_title="Old")
    unseeded = _state(
        AutoplayState(found=(CAND, SIM2_HIT), last_similar=SIM), items=(old,)
    )
    cases = (deleted, shelved, unseeded)
    assert [left_to_add(each)[0].seed_title for each in cases] == [
        "Deleted",
        "Shelved",
        None,
    ]


def test_a_similar_entry_finds_the_seed_title_in_history_queue_shelf_or_similar() -> (
    None
):
    rec = _rec("r1", "Song A", "seed0000000")
    bridge = _rec("sim1", "Sim 1", "sim00000001")
    alb = AlbumTrack("mock:alb1", "Alb 1", "Artist", None, 200.0)
    old_alb = AlbumTrack("mock:old1", "Old Alb", "Artist", None, 200.0)
    looked = AutoplayState(
        found=(CAND, SIM2_HIT),
        found_of=SEED,
        looked_up=(
            VideoAlbumTrack(CAND.hit.ref, None),
            VideoAlbumTrack(SIM2, alb),
            VideoAlbumTrack("youtube:other000001", old_alb),
        ),
    )
    cases = (
        _state(FOUND, history=(Track(SEED, "Old"), Track(SEED, "Song A"))),
        _state(
            FOUND,
            deck=Track("youtube:zero0000000", "Zero"),
            items=(Entry("q1", SEED, "Song A"),),
        ),
        _state(
            AutoplayState(found=(CAND,), found_of=SIM, last_similar=SIM2),
            history=(Track(SIM, "Sim 1", similar=True, seed_title="Song A"),),
        ),
        _state(
            FOUND,
            shelf=(_rec("r0", "Other", "other000000"), rec),
            played=(SEED,),
        ),
        _state(
            FOUND,
            shelf=(_rec("r2", "Sim 2", "sim00000002"),),
            items=(
                Entry(
                    "q0", "youtube:prev0000001", "Prev", similar=True, seed_title="Old"
                ),
                Entry("q1", SIM2, "Sim 2", similar=True, seed_title="Old"),
                Entry("q2", "shelf:r2", "Sim 2", similar=True, seed_title="Song A"),
                Entry("q3", SIM2, "Sim 2"),
            ),
        ),
        _state(
            looked,
            items=(
                Entry("q0", old_alb.ref, "Old Alb", similar=True, seed_title="Old"),
                Entry("q1", alb.ref, "Alb 1", similar=True, seed_title="Song A"),
            ),
        ),
        _state(
            AutoplayState(found=(CAND,), found_of=SIM, last_similar=SIM2),
            shelf=(bridge,),
            deck=Track("shelf:local", "Local"),
            history=(Track(SIM2, "Sim 2", similar=True, seed_title="Song A"),),
            played=(SIM,),
        ),
        _state(
            AutoplayState(found=(CAND,), found_of=SIM, last_similar=SIM2),
            shelf=(bridge, _rec("rLast", "Sim 2", "sim00000002")),
            deck=Track("shelf:rLast", "Sim 2"),
            history=(Track(SIM3, "Sim 3", similar=True, seed_title="Song A"),),
            played=(SIM,),
        ),
        _state(
            FOUND,
            deck=Track(SIM, "Sim 1", similar=True, seed_title="Song A"),
        ),
        _state(
            FOUND,
            shelf=(rec,),
            deck=Track(SIM, "Sim 1", similar=True, seed_title="Old"),
        ),
        _state(
            FOUND,
            shelf=(rec,),
            deck=Track(SIM, "Sim 1", similar=True, seed_title="Old"),
            history=(Track("youtube:earl0000000", "Old"),),
            played=(SEED,),
        ),
        _state(
            looked,
            shelf=(rec,),
            deck=Track("youtube:earl0000000", "Old"),
            items=(
                Entry("q0", old_alb.ref, "Old Alb", similar=True, seed_title="Old"),
            ),
            played=(SEED,),
        ),
    )
    assert [left_to_add(each)[0].seed_title for each in cases] == ["Song A"] * len(
        cases
    )


def test_a_rollover_to_the_last_similar_track_keeps_the_active_seed_title() -> None:
    rolled = AutoplayState(found=(CAND, SIM2_HIT), found_of=SIM, last_similar=SIM)
    prev = Entry("q0", "youtube:prev0000001", "Prev", similar=True, seed_title="Old")
    cases = (
        _state(
            rolled,
            deck=Track(SEED, "Mine"),
            history=(Track(SIM, "Sim 1", similar=True, seed_title="Old"),),
        ),
        _state(
            rolled,
            deck=Track(SIM, "Sim 1", similar=True, seed_title="Song A"),
            history=(Track("youtube:zero0000000", "Zero"),),
        ),
        _state(
            rolled,
            deck=Track("shelf:local", "Local"),
            history=(Track(SEED, "Song A"), Track(SIM, "Sim 1", similar=True)),
        ),
        _state(
            rolled,
            deck=Track("youtube:songx000000", "Song X"),
            items=(prev, Entry("q1", SIM2, "Sim 2", similar=True, seed_title="Song A")),
        ),
        _state(
            rolled,
            deck=Track("youtube:songx000000", "Song X"),
            items=(prev, Entry("q1", SIM, "Sim 1", similar=True, seed_title="Song A")),
        ),
        _state(
            rolled,
            deck=Track(SEED, "Mine"),
            items=(prev,),
        ),
        _state(rolled, shelf=(_rec("sim1", "Sim 1", "sim00000001"),)),
    )
    assert [left_to_add(each)[0].seed_title for each in cases] == [
        "Mine",
        "Song A",
        "Song A",
        "Song A",
        "Song A",
        "Mine",
        None,
    ]
