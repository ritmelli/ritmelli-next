from dataclasses import replace

from ritmelli.audio.effects import LoadDeck
from ritmelli.features.autoplay.state import AutoplayState
from ritmelli.features.library.ops.lufs_of import lufs_of
from ritmelli.features.library.ops.ref_by_id import ref_by_id
from ritmelli.features.playback.ops.filled import filled
from ritmelli.features.playback.ops.started import NowPlaying
from ritmelli.features.playback.state import PlaybackState
from ritmelli.features.queue.ops.follow import follow
from ritmelli.features.queue.ops.next_changed import next_changed
from ritmelli.features.queue.ops.video_of import ref_by_video
from ritmelli.features.queue.ops.wants_channel import wants_channel
from ritmelli.features.queue.state import ChannelWanted
from ritmelli.kernel import Outcome, State
from ritmelli.sources.effects import Resolved
from ritmelli.storage.effects import AudioFound


def play_stream(state: State, found: Resolved | AudioFound, /) -> Outcome[NowPlaying]:
    deck, video = state[PlaybackState], ref_by_id(state, found)
    start = 0.0 if deck.anchor is None else deck.anchor.seconds
    lufs = None if deck.track is None else lufs_of(state, deck.track.ref, video)
    load_deck = LoadDeck(
        found.stream, start, deck.repeat, lufs, video, lane="deck.load"
    )
    if deck.track is None:
        return Outcome(state, reply_on=load_deck)
    track = filled(deck.track, found)
    wanted = (ChannelWanted(),) if wants_channel(track) else ()
    told = state.put(replace(deck, track=track))
    counted = state[AutoplayState].counted
    given = track.video != deck.track.video
    if given and ref_by_video(track.ref, track.video) != counted:
        told = follow(told, track)
    events = (*wanted, *next_changed(state, told))
    return Outcome(told, events=events, reply_on=load_deck)
