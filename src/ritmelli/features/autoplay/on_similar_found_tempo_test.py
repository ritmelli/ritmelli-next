from ritmelli.features.autoplay.on_similar_found import similar_found
from ritmelli.features.autoplay.on_similar_found_test import ASKED, MINE, entry, similar
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import FindAlbumTrack, Resolve, SimilarFound


def test_after_the_measures_a_song_is_measured_and_a_clip_waits_its_album() -> None:
    deck = PlaybackState(Track("mock:deck", "Deck"), "playing")
    queue = QueueState(items=(MINE,), next_qid=5)
    start = State().put(deck).put(queue).put(AutoplayState(settled=True))
    added = entry("q5", "fits0000001")
    filled = start.put(QueueState(items=(MINE, added), next_qid=6))
    after = filled.put(AutoplayState(analyzing=added.ref, settled=True))
    found = SimilarFound(ASKED, (similar("fits0000001"),))
    resolve = Resolve(added.ref, lane="autoplay.tempo")
    assert similar_found(start, found) == Outcome(after, effects=(resolve,))
    clip = similar("fits0000001", "video")
    asked = (FindAlbumTrack(clip.hit, "video"),)
    clips = SimilarFound(ASKED, (clip,))
    video = entry("q5", "fits0000001", "video")
    queued = start.put(QueueState(items=(MINE, video), next_qid=6))
    assert similar_found(start, clips) == Outcome(queued, effects=asked)
