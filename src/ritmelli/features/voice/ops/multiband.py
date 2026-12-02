from ritmelli.features.voice.ops.butterworth import butterworth

CUTS = 3
COMPRESSOR = ("threshold_db", "ratio", "attack_ms", "release_ms", "gain_db")
NUMBERS = (
    *(f"cut_{cut}_hz" for cut in range(1, CUTS + 1)),
    *(f"band_{band}_{each}" for band in range(1, CUTS + 2) for each in COMPRESSOR),
)


def multiband(rate: float, *numbers: float) -> list[float]:
    rows = [float(CUTS)]
    for cut in numbers[:CUTS]:
        for kind in ("lowpass", "highpass"):
            section = butterworth(2, cut, kind, rate)[1:]
            rows += [2.0, *section, *section]
    return rows + list(numbers[CUTS:])
