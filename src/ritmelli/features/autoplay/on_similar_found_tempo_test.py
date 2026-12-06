from dataclasses import replace

from ritmelli.features.autoplay.on_similar_asked import similar_asked
from ritmelli.features.autoplay.on_similar_found import similar_found
from ritmelli.features.autoplay.on_similar_found_test import ASKED, MINE, entry, similar
from ritmelli.features.autoplay.ops.refuse import refuse_with_songs
from ritmelli.features.autoplay.state import AutoplayState, SimilarAsked, VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import FindAlbumTrack, Hit, Resolve, Similar, SimilarFound

SEED = PlaybackState(Track("youtube:seed0000000", "Seed"), "playing")
OTHER = similar("other000001")


def _video(video: str, title: str, channel: str, /) -> Similar:
    return Similar(Hit(f"youtube:{video}", title, 200.0, channel, None), "song")


def _queued(state: State, /) -> list[str]:
    return [each.ref for each in state[QueueState].items]


CLIP = _video("clipaa00001", "Aa - Bb (Official Video)", "AaVEVO")
LYRICS = _video("lyricaa0001", "Aa - Bb (Lyrics)", "Words")


def test_after_the_measures_a_song_is_measured_and_a_clip_waits_its_album() -> None:
    deck = PlaybackState(Track("mock:deck", "Deck"), "playing")
    queue = QueueState(items=(MINE,), next_qid=5)
    start = State().put(deck).put(queue).put(AutoplayState(settled=True))
    added = entry("q5", "fits0000001")
    filled = start.put(QueueState(items=(MINE, added), next_qid=6))
    found = SimilarFound(ASKED, (similar("fits0000001"),))
    measuring = AutoplayState(
        found=found.tracks, analyzing=added.ref, analyzing_duration=200.0, settled=True
    )
    after = filled.put(measuring)
    resolve = Resolve(added.ref, lane="autoplay.tempo")
    assert similar_found(start, found) == Outcome(after, effects=(resolve,))
    clip = similar("fits0000001", "video")
    asked = (FindAlbumTrack(clip.hit, "video"),)
    clips = SimilarFound(ASKED, (clip,))
    video = entry("q5", "fits0000001", "video")
    listed = start.put(AutoplayState(found=clips.tracks, settled=True))
    queued = listed.put(QueueState(items=(MINE, video), next_qid=6))
    assert similar_found(start, clips) == Outcome(queued, effects=asked)
    both = SimilarFound(ASKED, (clip, similar("fits0000002")))
    assert similar_found(start, both).effects == asked


def test_the_look_asks_the_first_to_measure_once_ordered_by_tempo() -> None:
    deck = PlaybackState(Track("youtube:seed0000000", "Deck", 240.0, "Alpha"))
    analyzed = (
        VideoTempo("youtube:seed0000000", Tempo(100.0, 100.0)),
        VideoTempo("youtube:near0000001", Tempo(101.0, 101.0)),
    )
    start = State().put(deck).put(AutoplayState(analyzed=analyzed, settled=True))
    names = (("alfa", "Alpha"), ("beta", "Beta"), ("near", "Alpha"))
    hits = (Hit(f"youtube:{n}0000001", n, 200.0, c, None) for n, c in names)
    tracks = tuple(Similar(hit, "song") for hit in hits)
    done = similar_found(start, SimilarFound(ASKED, tracks))
    order = [each.title for each in done.state[QueueState].items]
    asked = (Resolve("youtube:alfa0000001", lane="autoplay.tempo"),)
    assert (order, done.effects) == (["beta", "near", "alfa"], asked)


def test_an_answer_for_a_video_the_deck_left_for_a_chosen_one_is_dropped() -> None:
    answer = SimilarFound(ASKED, (similar("new00000000"),))
    video = State().put(PlaybackState(Track("youtube:chosen00001", "Chosen")))
    assert similar_found(video, answer).state[QueueState].items == ()


def test_the_radio_leaves_out_the_song_on_the_deck_by_its_artist_and_title() -> None:
    deck = Track("youtube:seed0000000", "Aa Bb - Cc (Official Video)", 200.0, "Aa Bb")
    start = State().put(PlaybackState(deck, "playing"))
    radio = (_video("songcc00001", "Cc", "Aa Bb"), OTHER)
    done = similar_found(start, SimilarFound(ASKED, radio))
    assert _queued(done.state) == [OTHER.hit.ref]


def test_of_the_clip_and_the_lyrics_of_one_song_only_the_first_comes_in() -> None:
    done = similar_found(State().put(SEED), SimilarFound(ASKED, (CLIP, LYRICS, OTHER)))
    assert _queued(done.state) == [CLIP.hit.ref, OTHER.hit.ref]


def test_a_song_queued_removed_or_played_stays_out_of_the_next_answers() -> None:
    clip = entry("q9", "clipaa00001")
    clip = replace(clip, title=CLIP.hit.title, channel=CLIP.hit.channel)
    answer = SimilarFound(ASKED, (LYRICS, OTHER))
    first = similar_found(State().put(SEED).put(QueueState(items=(clip,))), answer)
    left = replace(first.state[QueueState], items=first.state[QueueState].items[1:])
    second = similar_found(refuse_with_songs(first.state.put(left), (clip,)), answer)
    played = Track("youtube:clipcc00001", "Cc - Dd (Official Video)", 200.0, "CcVEVO")
    deck = second.state.put(PlaybackState(played, "playing"))
    started = similar_asked(deck, SimilarAsked(new_track=True)).state
    moved = started.put(PlaybackState(Track("youtube:next0000001", "Next"), "playing"))
    lyrics = _video("lyriccc0001", "Cc - Dd (Lyrics)", "Words")
    later = SimilarFound(ASKED, (LYRICS, lyrics, similar("other000002")))
    third = similar_found(moved, later)
    queues = [_queued(each.state) for each in (first, second, third)]
    once = [OTHER.hit.ref]
    assert queues == [[clip.ref, *once], once, [*once, "youtube:other000002"]]
