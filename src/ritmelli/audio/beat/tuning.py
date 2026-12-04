from ritmelli.kernel.constant import Constant

HOP = Constant(512, "samples", why="The step from one onset value to the next.")
FFT_SIZE = Constant(2048, "samples", why="The window of each spectrum an onset reads.")
BPM_MIN = Constant(60.0, "BPM", why="The slowest tempo the two guesses look at.")
BPM_MAX = Constant(200.0, "BPM", why="The fastest tempo the two guesses look at.")
BPM_CENTER = Constant(120.0, "BPM", why="The likeliest tempo: the double or the half.")
OCTAVE_SPREAD = Constant(1.0, "octaves", why="How wide the pull to BPM_CENTER is.")
SLOW_BPM = Constant(60.0, "BPM", why="A grid sits from this to twice this: the beat.")
AGREE = Constant(0.02, "ratio", why="Two tempos this close agree, but for an octave.")
KICK_HZ = Constant(150.0, "Hz", why="The kick band, which tells beat from offbeat.")
NEAR = Constant(0.125, "periods", why="How far a short stretch moves a long grid.")
SNARE_LOW_HZ = Constant(1500.0, "Hz", why="The snare and the clap start here.")
SNARE_HIGH_HZ = Constant(5000.0, "Hz", why="The snare and the clap end here.")
PEAK_MIN = Constant(0.25, "ratio", why="Less autocorrelation at the period: no beat.")
RIVAL_MAX = Constant(0.92, "ratio", why="A far phase this close: maybe the offbeat.")
KICK_DECIDES = Constant(0.8, "ratio", why="Weaker side under this: the kick decides.")
SNARE_MARGIN = Constant(1.3, "times", why="Snare hits another tempo this much harder.")
SNARE_SWAP = Constant(2.0, "times", why="Harder by this, halves agreeing: snare wins.")
MODEL_FRAMES_PER_S = Constant(
    50, "frames/s", why="The frame rate the downbeat model was trained on."
)
MODEL_LEAD = Constant(
    0.038, "s", why="The beats of the model land this much after those of the onsets."
)
MODEL_STEADY = Constant(
    0.9, "ratio", why="Steady beats have this share of their gaps near the median gap."
)
