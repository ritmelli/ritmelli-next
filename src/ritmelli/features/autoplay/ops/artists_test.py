from ritmelli.features.autoplay.ops.artists import artists
from ritmelli.features.playback.state import Track

SEPARATED = (
    "Aa (Band), Bb [Live] & Cc + Dd / Ee x Ff e Gg y Hh and Ii feat. Jj ft. Kk"
    " featuring Ll with Mm part. Nn"
)
READ = (
    ("Song", SEPARATED, "aa bb cc dd ee ff gg hh ii jj kk ll mm nn"),
    ("Oo - Song (feat. Pp) Live", "Zoé 21 - Topic", "zoe21 oo pp"),
    ("Qq \u2013 Song [ft. Rr] HD", "LabelVEVO", "label qq rr"),
    ("Ss \u2014 Song featuring Tt (Official Video) HD", None, "ss tt"),
    ("Uu \u2012 Song - Remix feat. Vv [Official Video] HD", "Ww", "ww uu vv"),
    ("Song ft. Xx (featuring Yy) [with Zz]", "Ww", "ww xx yy zz"),
)


def test_the_names_of_the_channel_and_of_the_title_as_v070_read_them() -> None:
    for title, channel, names in READ:
        found = artists(Track("youtube:00000000000", title, None, channel))
        assert found == frozenset(names.split()), title
