STEPS = (0.1, 0.02, 0.005)


def agc(
    _rate: float, target_db: float, gate_db: float, ceiling_db: float, /
) -> list[float]:
    return [target_db, gate_db, ceiling_db, *STEPS]
