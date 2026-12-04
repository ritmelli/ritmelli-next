from ritmelli.audio.messages import RATE
from ritmelli.audio.voice_changer.tuning import BATCH, SEAM_S


def latency_ms() -> float:
    return (BATCH / RATE + SEAM_S) * 1000
