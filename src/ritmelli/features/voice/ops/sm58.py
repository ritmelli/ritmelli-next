OCTAVES_DB = (
    (0.0, 0.8, 1.7, 2.7, 3.9, 5.2),
    (6.6, 6.5, 6.3, 6.1, 5.5, 4.4),
    (3.2, 1.9, 0.4, -0.9, -2.4, -3.8),
    (-5.0, -4.4, -4.8, -5.3, -5.1, -4.1),
    (-3.4, -3.3, -2.6, -1.6, -0.5, 0.1),
    (0.2, -0.2, -0.1, 1.3, 4.2, 5.4),
    (5.1, 7.9, 8.7, 6.7, 5.3, 3.1),
    (-0.8, -0.8, 0.0, -0.7, 0.0, -2.7),
    (-9.9, -12.0, -12.0, -12.0),
)
POINTS = 961


def sm58(rate: float, taps: float, /) -> list[float]:
    import numpy as np
    from scipy import signal

    curve_db = [db for octave in OCTAVES_DB for db in octave]
    hz = np.linspace(0, rate / 2, POINTS)
    curve_hz = 50 * 2 ** (np.arange(len(curve_db)) / 6)
    above = np.interp(np.log(hz[1:]), np.log(curve_hz), curve_db)
    gain = 10 ** (np.concatenate(([curve_db[0]], above)) / 20)
    fir = signal.firwin2(int(taps), hz / (rate / 2), gain)
    return [taps, *signal.minimum_phase(fir, "homomorphic", half=False).tolist()]
