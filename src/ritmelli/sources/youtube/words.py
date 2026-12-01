import difflib
import re
import unicodedata

from ritmelli.kernel import Constant

IGNORED = frozenset(
    "mc dj e do da de dos das o a os as the musica musicas uma um".split()
)
INITIALS = re.compile(r"\b(?:[a-z0-9]\.){2,}")
ALPHANUMERIC = re.compile(r"[a-z0-9]+")
VERSION = re.compile(
    r"\b(?:ao vivo|live|remix|slowed|sped up|speed up|acustic[oa]|acoustic|cover"
    r"|karaoke|instrumental|reverb|8d|funk remix|versao)\b"
)
CLOSE = Constant(
    0.8,
    "ratio",
    why="A request may miss a letter or two of an artist's name and still name it.",
)
SHORT = Constant(
    5,
    "letters",
    why="Close spelling took a short one-word request for an artist with one letter"
    " more, so a request of fewer letters than this matches only an equal word.",
)


def plain(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in decomposed if not unicodedata.combining(c))


def words(text: str) -> list[str]:
    joined = INITIALS.sub(lambda dotted: dotted[0].replace(".", ""), plain(text))
    return [word for word in ALPHANUMERIC.findall(joined) if word not in IGNORED]


def _close(word: str, name: str) -> bool:
    return difflib.SequenceMatcher(None, word, name).ratio() >= CLOSE


def only_artist(request: str, artist: str) -> bool:
    names = words(artist)
    asked = words(request)
    exact = len(asked) == 1 and len(asked[0]) < SHORT
    return bool(asked) and all(
        any(word == name or (not exact and _close(word, name)) for name in names)
        for word in asked
    )


def _spaced(text: str) -> str:
    return " ".join(ALPHANUMERIC.findall(plain(text)))


def extra_version(request: str, title: str) -> bool:
    found = VERSION.search(_spaced(title))
    return found is not None and not re.search(rf"\b{found[0]}\b", _spaced(request))
