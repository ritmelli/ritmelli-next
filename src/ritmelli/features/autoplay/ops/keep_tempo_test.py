from ritmelli.features.autoplay.ops.keep_tempo import keep_tempo
from ritmelli.features.autoplay.state import AutoplayState, VideoTempo
from ritmelli.features.library.state import Tempo
from ritmelli.kernel import Outcome, State
from ritmelli.storage.effects import SaveTempos

OLD = VideoTempo("youtube:video000001", Tempo(90.0, None))
FAILED = VideoTempo("youtube:failed00001", None)
NOW = VideoTempo(OLD.ref, Tempo(98.0, 100.0))


def test_a_new_measure_replaces_its_video_row_and_a_failed_row_is_not_saved() -> None:
    start = State().put(AutoplayState(analyzed=(OLD, FAILED)))
    done = State().put(AutoplayState(analyzed=(FAILED, NOW)))
    assert keep_tempo(start, OLD.ref, NOW.tempo) == Outcome(
        done, effects=(SaveTempos((NOW,)),)
    )
