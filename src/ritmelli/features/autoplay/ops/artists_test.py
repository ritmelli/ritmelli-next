from ritmelli.features.autoplay.ops.artists import artists
from ritmelli.features.queue.state import Entry

SEPARATED = (
    "Aa (Band), Bb [Live] & Cc + Dd / Ee x Ff e Gg y Hh and Ii feat. Jj ft. Kk"
    " featuring Ll with Mm part. Nn"
)
READ = (
    ("Song", SEPARATED, None, "aa bb cc dd ee ff gg hh ii jj kk ll mm nn"),
    ("Oo - Song (feat. Pp) Live", "Zoé 21 - Topic", None, "zoe21 oo pp"),
    ("Qq \u2013 Song [ft. Rr] HD", "LabelVEVO", "video", "label qq rr"),
    ("Ss \u2014 Song featuring Tt (Official Video) HD", None, None, "ss tt"),
    (
        "Uu \u2012 Song - Remix feat. Vv X [Official Video] HD",
        "Ww - Topic ",
        "song",
        "ww uu vvx",
    ),
    ("Ww - Song ft. Xx (featuring Yy) [with Zz]", "Lyrics", "upload", "ww xx yy zz"),
)


def test_the_names_of_the_channel_and_of_the_title_as_v070_read_them() -> None:
    for title, channel, kind, names in READ:
        found = artists(Entry("q1", "mock:one", title, channel=channel, kind=kind))
        assert found == frozenset(names.split()), title
