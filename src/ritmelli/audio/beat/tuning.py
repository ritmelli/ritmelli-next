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
MODEL_FRAMES_PER_S = Constant(
    50, "frames/s", why="The frame rate the downbeat model was trained on."
)
