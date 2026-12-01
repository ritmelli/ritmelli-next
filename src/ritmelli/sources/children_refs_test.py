import sys
from importlib.machinery import ModuleSpec
from types import ModuleType

import pytest

from ritmelli.kernel.effect import THREADS
from ritmelli.sources import children
from ritmelli.sources.children import SourceFailed
from ritmelli.sources.effects import Hit


def test_a_ref_splits_at_its_first_colon_when_its_prefix_has_a_source(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    source = ModuleType("ritmelli.sources.planted.source")
    source.__spec__ = ModuleSpec(source.__name__, None)
    monkeypatch.setitem(sys.modules, source.__name__, source)
    link = "https://www.youtube.com/watch?v=abcdefghijk"
    assert children.split(f"planted:{link}") == ("planted", link)


def test_a_prefix_whose_module_is_no_package_or_does_not_exist_has_no_source() -> None:
    with pytest.raises(SourceFailed, match=r"^no source for mock$"):
        children.split("mock:x")
    with pytest.raises(SourceFailed, match=r"^no source for shelf$"):
        children.split("shelf:x")


def test_a_hit_of_the_protocol_becomes_a_hit() -> None:
    thumb = "https://i.ytimg.com/vi/abcdefghijk/mqdefault.jpg"
    data = {"ref": "youtube:abcdefghijk", "title": "Paper Moons", "thumb": thumb}
    hit = children.hit(data | {"duration": 186.0, "channel": None})
    assert hit == Hit("youtube:abcdefghijk", "Paper Moons", 186.0, None, thumb)


def test_the_rail_keeps_one_place_for_each_thread_of_the_sources_rail() -> None:
    assert children.places.qsize() == THREADS["sources"]
