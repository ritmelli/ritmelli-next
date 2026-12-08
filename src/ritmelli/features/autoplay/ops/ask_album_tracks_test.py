from ritmelli.features.autoplay.ops.ask_album_tracks import next_album_lookups
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import FindAlbumTrack, Hit, Similar


def clip(n: int, /) -> Similar:
    return Similar(
        Hit(f"youtube:clip00000{n:02d}", f"Clip {n}", 200.0, None, None), "video"
    )


def test_at_most_five_lookups_go_out_and_refs_already_out_are_skipped() -> None:
    assert next_album_lookups(State()) == Outcome(State())
    clips = tuple(map(clip, range(7)))
    first = next_album_lookups(State().put(AutoplayState(found=clips)))
    five = tuple(FindAlbumTrack(each.hit, "video") for each in clips[:5])
    refs = tuple(each.hit.ref for each in clips[:5])
    assert first == Outcome(
        State().put(AutoplayState(found=clips, looking_up=refs)), effects=five
    )
    assert next_album_lookups(first.state) == Outcome(first.state)
    three = State().put(AutoplayState(found=clips, looking_up=refs[:3]))
    more = next_album_lookups(three)
    assert more.effects == tuple(
        FindAlbumTrack(each.hit, "video") for each in clips[3:5]
    )
    assert more.state[AutoplayState].looking_up == refs


def test_a_repeated_ref_in_the_radio_is_asked_once() -> None:
    first, second = clip(0), clip(1)
    copy = Similar(Hit(first.hit.ref, "Again", 200.0, None, None), "video")
    found = (first, copy, second)
    out = next_album_lookups(State().put(AutoplayState(found=found)))
    asked = (FindAlbumTrack(first.hit, "video"), FindAlbumTrack(second.hit, "video"))
    refs = (first.hit.ref, second.hit.ref)
    assert out == Outcome(
        State().put(AutoplayState(found=found, looking_up=refs)), effects=asked
    )
