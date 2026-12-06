def thumb(video: str | None, /) -> str | None:
    return f"https://i.ytimg.com/vi/{video}/mqdefault.jpg" if video else None
