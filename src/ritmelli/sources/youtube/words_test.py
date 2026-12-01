from ritmelli.sources.youtube import words

VERSIONS = (
    "Ao Vivo",
    "Live",
    "Remix",
    "Slowed",
    "Sped-Up",
    "Speed Up",
    "Acústico",
    "Acústica",
    "Acoustic",
    "Cover",
    "Karaoke",
    "Instrumental",
    "Reverb",
    "8D",
    "Versão",
)


def test_initials_join_accents_leave_and_the_words_that_do_not_count_go() -> None:
    assert words.words("L.4. Lúmen Vol.5.0") == ["l4", "lumen", "vol", "5", "0"]
    fillers = "MC DJ e do da de dos das o a os as the música músicas uma um"
    assert words.words(fillers) == []


def test_a_request_spelled_close_to_the_artist_names_the_artist() -> None:
    assert words.only_artist("lumin", "Lumen")
    assert words.only_artist("Vale Lumin", "Lumen Vale")


def test_a_short_one_word_request_matches_only_an_equal_word() -> None:
    assert not words.only_artist("Vale", "Valen")
    assert words.only_artist("Vale", "Lumen Vale")


def test_a_word_left_over_or_no_word_at_all_is_not_only_the_artist() -> None:
    assert not words.only_artist("Lumen Vale Paper Moons", "Lumen Vale")
    assert not words.only_artist("a música", "Lumen Vale")


def test_a_version_the_request_did_not_say_is_extra() -> None:
    missed = [
        version
        for version in VERSIONS
        if not words.extra_version("Paper Moons", f"Paper Moons ({version})")
    ]
    assert missed == []
    assert words.extra_version("Paper Moons remix", "Paper Moons (Funk Remix)")
    assert words.extra_version("Paper Moons alive and lively", "Paper Moons - Live")


def test_a_version_the_request_said_or_no_version_is_not_extra() -> None:
    assert not words.extra_version("Paper Moons acústico", "Paper Moons (Acústico)")
    assert not words.extra_version("Paper Moons sped-up", "Paper Moons (Sped Up)")
    assert not words.extra_version("Paper Moons", "Alive and Lively")
