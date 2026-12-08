from ritmelli.kernel.constant import Constant

OVERLAP_MAX_S = Constant(8.0, "s", why="The longest overlap, the one of a fade-out.")
HARD_OVERLAP_S = Constant(
    0.25, "s", why="A hard ending overlaps only as much as keeps a click away."
)
SILENCE = Constant(
    10 ** (-48 / 20),
    "rms",
    why="A block under it is silence, before and after the sound.",
)
FADE_DB = Constant(
    3.0,
    "dB",
    why="The drop starts where the level falls this far under its usual level.",
)
FADE_MIN_S = Constant(1.5, "s", why="A shorter drop is a hard ending.")
LOW_DB = Constant(
    20.0,
    "dB",
    why="This far under the usual level a fade is over for the ear: its tail is cut.",
)
HEADROOM_S = Constant(
    0.3,
    "s",
    why="A plan comes in only while its handover is still this far ahead; a late"
    " volume transition, while it is ahead at all.",
)
DJ_BEATS = Constant(
    16,
    "beats",
    why="Four bars: with no body measured, a quiet next track comes in this many"
    " beats of the outgoing one before the bass swap.",
)
DJ_MIN_BEATS = Constant(
    8,
    "beats",
    why="A quiet intro comes in under the outgoing track early enough for its body"
    " to land on the bass swap, in steps of a bar, and never later than this.",
)
DJ_MAX_BEATS = Constant(
    32, "beats", why="A quiet intro never comes in earlier than this many beats."
)
DJ_MAX_S = Constant(
    24.0,
    "s",
    why="Nor longer than this before the bass swap: a longer intro comes in from"
    " inside itself, a whole number of bars before its body.",
)
BODY_DB = Constant(
    3.0,
    "dB",
    why="The body of a track, what comes after its intro, starts where the level"
    " comes this close to its usual level.",
)
BODY_STAYS_S = Constant(
    2.0, "s", why="And stays there this long: a lone hit of the intro is no body."
)
BODY_MAX_S = Constant(
    45.0,
    "s",
    why="A body found later than this after the start sits too near the end of"
    " what is decoded of the next track.",
)
END_CUT_S = Constant(
    1.0,
    "s",
    why="In a hard ending on the beat, the next track comes in at most this long"
    " before the end for the ear: the end of the sound, or the start of a tail"
    " that HARD_TAIL_S leaves behind. What a volume transition plays up to there"
    " is not cut.",
)
HARD_TAIL_S = Constant(
    3.0,
    "s",
    why="In a hard ending on the beat, a tail under LOW_DB this short after the drop"
    " is the echo of the last hit, left behind. A longer one is quiet music.",
)
LOW_INTRO_BEATS = Constant(
    8,
    "beats",
    why="In a hard ending on the beat, a quiet next track that reaches its body only"
    " this many beats after its start comes in under the outgoing one, as in a fade.",
)
LOW_INTRO_S = Constant(
    2.0,
    "s",
    why="A next track this long under LOW_DB from its start comes in underneath."
    " One heard from its start comes in at the swap, or it plays voice over voice.",
)
LEVELS_MAX = Constant(
    9000,
    "blocks",
    why="90 s, more than the next track decodes ahead: with less, its start fell out of the levels and it came in late.",
)
GRID_S = Constant(20.0, "s", why="Each track's beat grid is measured on this much.")
GRID_MIN_S = Constant(12.0, "s", why="With less kept of a track, the beat is not used.")
PHASE_S = Constant(8.0, "s", why="A long grid drifts: its beat is placed on this much.")
PHASE_IN_S = Constant(
    6.0,
    "s",
    why="Where the next track comes in as a hard ending stops, its first beat is"
    " placed on this much of it as it plays, stretched: a long grid drifts.",
)
PHASE_RAMP_S = Constant(
    1.0,
    "s",
    why="Where the next track comes in before the bass swap, its first beat is placed"
    " on what it plays at the tempo of the outgoing one and this much of its"
    " return ramp.",
)
COMB_MIN = Constant(3.0, "times", why="A comb under this over its mean finds no beat.")
EARLY_BEAT_S = Constant(0.06, "s", why="A phase this short of a period is the start.")
TEMPO_MAX = Constant(0.05, "ratio", why="6.4% sounded unlike the track; 4.9% did not.")
HELD_BEATS = Constant(8, "beats", why="Chosen by ear; then the next one eases back.")
HARD_FADE_IN_S = Constant(0.005, "s", why="The next one comes in full but for a click.")
HARD_FADE_OUT_S = Constant(1.0, "s", why="The outgoing one falls this long at most.")
PHASE_BEFORE_S = Constant(
    4.0,
    "s",
    why="Where the next one comes in before the bass swap, the beat of the outgoing"
    " one is placed from this long before it comes in.",
)
PHASE_MIN_S = Constant(
    4.0,
    "s",
    why="A beat placed on audio that changed speed gets at least this much of it: the"
    " outgoing track's up to the bass swap, the next track's where it comes in"
    " before the bass swap.",
)
OUT_SPEED_MAX = Constant(
    0.02,
    "ratio",
    why="Past TEMPO_MAX the outgoing track plays the rest, up to this: 2% on it and"
    " 3.9% on the next went unheard; 4.9% on the outgoing one was heard.",
)
RAMP_CLEAR_S = Constant(
    0.5,
    "s",
    why="The ramp of the outgoing track ends this long before its beat is placed:"
    " there its speed is already steady.",
)
OUT_HEADROOM_S = Constant(
    12.0,
    "s",
    why="The outgoing ramp runs only while it is still this far ahead of the clock.",
)
BASS_HZ = Constant(180.0, "Hz", why="Below it, one track at a time: the basses swap.")
DJ_OUT_BEATS = Constant(
    4, "beats", why="After the bass swap, the outgoing one fades in this many beats."
)
DJ_IN_LEVEL = Constant(
    0.5,
    "ratio",
    why="Before the swap, the next track rises only to this, as on the fader of a DJ:"
    " masters already reach the ceiling, and two at full summed to twice it.",
)
USUAL_BEATS = Constant(
    30, "beats", why="The usual peak is taken on the beats from 2 back to under this."
)
HIT_DB = Constant(
    6.0, "dB", why="A DJ cuts on the last hit that peaks this close to the usual one."
)
HIT_BEATS = Constant(
    8, "beats", why="Two bars back at most: an earlier hit is not the end of the track."
)
HIT_DROP_BEATS = Constant(
    2, "beats", why="Nor further than this before the drop, where the body ends."
)
CUT_LEAD_MAX_S = Constant(
    0.35, "s", why="More of the next before its first beat would play over the cut."
)
CUT_RAMP_S = Constant(0.01, "s", why="The track on air closes this fast, no click.")
CUT_BEFORE_S = Constant(
    0.005, "s", why="It is closed this long before the hit the next one lands on."
)
ECHO_IN_S = Constant(0.005, "s", why="Each echo comes in full but for a click.")
ECHO_REPEATS = Constant(6, "times", why="Chosen by ear: the echo dies under the next.")
ECHO_LEVEL = Constant(0.6, "ratio", why="The first echo stays under the next track.")
ECHO_FALL = Constant(0.5, "ratio", why="Each echo this much of the one before it.")
ECHO_HEARD_S = Constant(
    30.0, "s", why="The model hears the beat of the echo on this: 12 s was unsteady."
)
RENDER_S = Constant(
    0.15,
    "s",
    why="A volume transition whose handover comes sooner than this past"
    " HEADROOM_S from the clock is late. It keeps no headroom and hands over about"
    " this after the clock at the soonest, or at the end of its file if that comes"
    " first: time to render its splice and arm it.",
)
JOURNAL_DAYS = Constant(
    7,
    "days",
    why="The journal of transitions keeps this long: it grew a file a day forever.",
)
