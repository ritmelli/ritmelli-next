from ritmelli.features.request.on_songs_failed import songs_failed
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import FindSongs, SearchTracks, SongsFailed


def test_a_song_search_that_failed_searches_videos_with_its_count_and_tag() -> None:
    failed = SongsFailed(FindSongs("wave", 8, tag="queue another"), "it broke")
    searched = SearchTracks("wave", 8, 0, tag="queue another")
    assert songs_failed(State(), failed) == Outcome(State(), reply_on=searched)
