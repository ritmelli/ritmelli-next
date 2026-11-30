import re

VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")
LINK = re.compile(r"(?:v=|youtu\.be/|shorts/|embed/)([A-Za-z0-9_-]{11})")


def thumb(video: str) -> str:
    return f"https://i.ytimg.com/vi/{video}/mqdefault.jpg"


def target(text: str) -> str:
    if VIDEO_ID.match(text):
        return f"https://www.youtube.com/watch?v={text}"
    if text.startswith(("http://", "https://")):
        return text
    raise ValueError("not a video id or a link")


def video_id(text: str) -> str:
    if VIDEO_ID.match(text):
        return text
    if found := LINK.search(text):
        return found[1]
    raise ValueError("not a YouTube video id")
