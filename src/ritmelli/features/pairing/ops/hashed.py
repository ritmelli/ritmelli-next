import hashlib


def hashed(key: str, /) -> str:
    return hashlib.sha256(key.encode()).hexdigest()
