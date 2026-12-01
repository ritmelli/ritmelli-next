GENERATOR = 1
LEVELS_DB = (-40, -48)
KEPT = (0.7, 0.022, 0.6, 0.3, 0.6, 0.03, 0.002, 3.0)


def radio(_rate: float, /) -> list[float]:
    return [*(10 ** (db / 20) for db in LEVELS_DB), *KEPT]
