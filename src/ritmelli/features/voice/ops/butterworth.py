def butterworth(
    order: float, hz: float | list[float], kind: str, rate: float, /
) -> list[float]:
    from scipy import signal

    sections = signal.butter(int(order), hz, kind, output="sos", fs=rate)
    return [float(len(sections)), *sections[:, [0, 1, 2, 4, 5]].ravel().tolist()]
