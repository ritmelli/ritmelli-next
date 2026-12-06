from dataclasses import replace

from ritmelli.features.autoplay.on_similar_asked import similar_asked
from ritmelli.features.autoplay.on_similar_found import similar_found
from ritmelli.features.autoplay.on_similar_found_test import ASKED, entry, similar
from ritmelli.features.autoplay.ops.refuse import refuse_with_songs
from ritmelli.features.autoplay.state import SimilarAsked
from ritmelli.features.playback.state import PlaybackState, Track
from ritmelli.features.queue.state import QueueState
from ritmelli.kernel import State
from ritmelli.sources.effects import Hit, Similar, SimilarFound

SEED = PlaybackState(Track("youtube:seed0000000", "Seed"), "playing")
OTHER = similar("other000001")


def _video(video: str, title: str, channel: str, /) -> Similar:
    return Similar(Hit(f"youtube:{video}", title, 200.0, channel, None), "song")


def _queued(state: State, /) -> list[str]:
    return [each.ref for each in state[QueueState].items]


CLIP = _video("clipaa00001", "Aa - Bb (Official Video)", "AaVEVO")
LYRICS = _video("lyricaa0001", "Aa - Bb (Lyrics)", "Words")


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
