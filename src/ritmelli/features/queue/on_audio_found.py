from ritmelli.features.playback.ops.play_stream import play_stream
from ritmelli.features.playback.ops.started import NowPlaying
from ritmelli.kernel import Outcome, State, on
from ritmelli.storage.effects import AudioFound


@on(AudioFound)
def audio_found(state: State, event: AudioFound, /) -> Outcome[NowPlaying]:
    return play_stream(state, event)
