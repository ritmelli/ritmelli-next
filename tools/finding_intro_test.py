import re
from pathlib import Path

import finding


def test_the_intro_names_no_path_and_points_to_a_section_of_the_guide() -> None:
    text = finding.INTRO.replace("`tools/finding.py`", "")
    section = re.search(r"See (\w+) in the contributor guide\.", text)
    guide = Path(__file__).parents[1] / "docs" / "CONTRIBUTING.md"
    assert not re.search(r"/|\w\.\w", text)
    assert section and f"\n## {section[1]}\n" in guide.read_text("utf-8")
