import finding


def test_the_intro_names_no_other_path_and_no_label() -> None:
    text = finding.INTRO.replace("`tools/finding.py`", "")
    assert "/" not in text
    assert not [label for label in finding.LABELS if f"`{label}`" in text]
