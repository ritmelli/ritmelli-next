from dataclasses import replace

from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.library.on_downloaded import downloaded
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.kernel import State
from ritmelli.sources.effects import DownloadAudio, Downloaded, Hit


def test_a_downloaded_title_updates_only_a_matching_chosen_seed_title() -> None:
    video = "youtube:bbbbbbbbbbb"
    hit = Hit(video, "Two", 180.0, "Channel", "thumb")
    event = Downloaded(DownloadAudio(video, video), "b.webm", hit, "2026-01-01")
    seed = AutoplayState(found_of=video, seed_title="Old")
    other = replace(seed, found_of="youtube:other000001")
    raw = Track(video, "https://youtu.be/bbbbbbbbbbb")
    cases = (
        (seed, PlaybackState(raw, "loading")),
        (seed, PlaybackState(raw, "playing")),
        (seed, PlaybackState(replace(raw, similar=True), "playing")),
        (other, PlaybackState(raw, "playing")),
        (seed, PlaybackState(Track("mock:one", "One"), "playing")),
        (seed, PlaybackState()),
    )
    got = [downloaded(State().put(a).put(d), event).state for a, d in cases]
    assert [s[AutoplayState].seed_title for s in got] == ["Two", "Two", *["Old"] * 4]
