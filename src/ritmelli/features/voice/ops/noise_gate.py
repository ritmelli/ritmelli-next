RATIOS_DB = (12, 8, 24, -12)
KEPT = (0.15, 0.1, 0.98, 0.3, 3.0, 0.001)


def noise_gate(_rate: float, floor_db: float, /) -> list[float]:
    return [*(10 ** (db / 20) for db in (floor_db, *RATIOS_DB)), *KEPT]
