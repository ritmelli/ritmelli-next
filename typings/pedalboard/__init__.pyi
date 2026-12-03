import numpy as np
from numpy.typing import NDArray

def time_stretch(
    input_audio: NDArray[np.float32],
    samplerate: float,
    *,
    stretch_factor: float,
    pitch_shift_in_semitones: float | NDArray[np.float64],
) -> NDArray[np.float32]: ...
