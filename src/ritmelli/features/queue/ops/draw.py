import hashlib


def draw(seed: int, below: int, /) -> tuple[int, int]:
    digest = hashlib.sha256(str(seed).encode()).digest()
    after = int.from_bytes(digest[:8]) % 2**63
    return after % below, after
