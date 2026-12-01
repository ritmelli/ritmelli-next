ATTENUATION_DB = 90


def half_band(
    _rate: float, drive_db: float, doublings: float, taps: float, /
) -> list[float]:
    import numpy as np
    from scipy import signal

    window = ("kaiser", signal.kaiser_beta(ATTENUATION_DB))
    fir = signal.firwin(int(taps), 0.5, window=window)
    offset = np.arange(int(taps)) - (int(taps) - 1) // 2
    fir[(offset % 2 == 0) & (offset != 0)] = 0.0
    return [drive_db, doublings, taps, *fir.tolist()]
