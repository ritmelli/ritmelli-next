import re

VIDEO = re.compile(r"[A-Za-z0-9_-]{11}")
LINK = re.compile(r"(?:v=|youtu\.be/|shorts/|embed/)([A-Za-z0-9_-]{11})")


def video_id(given: str, /) -> str | None:
    link = LINK.search(given)
    return link[1] if link else given if VIDEO.fullmatch(given) else None
