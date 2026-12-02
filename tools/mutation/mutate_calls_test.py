from pathlib import Path

from mutate_test import every_change

ARGUMENTS = """TEXT = raw.decode("utf-8", errors="replace")
NAMES = tuple(name for name in names)
ROW = Row(
    abc, d
)


class Progressed(Event, feature="library"):
    pass
"""
ARGUMENTS_DROPPED = """planted.py:1: <module>: TEXT = raw.decode('utf-8', errors='replace') -> pass
planted.py:1: <module>: raw.decode('utf-8', errors='replace') -> raw
planted.py:1: <module>: 'utf-8' -> *()
planted.py:1: <module>: errors='replace' -> **{}
planted.py:2: <module>: NAMES = tuple((name for name in names)) -> pass
planted.py:2: <module>: (name for name in names) -> ()
planted.py:3: <module>: ROW = Row(abc, d) -> pass
planted.py:4: <module>: abc -> *()
planted.py:4: <module>: d -> *()
planted.py:8: Progressed: feature='library' -> **{}
"""
CHAIN = """NAME = name.replace("-", "_").lower()
log.append(NAME)
"""
CHAIN_CUT = """planted.py:1: <module>: NAME = name.replace('-', '_').lower() -> pass
planted.py:1: <module>: name.replace('-', '_').lower() -> name.replace('-', '_')
planted.py:1: <module>: name.replace('-', '_') -> name
planted.py:1: <module>: '-' -> *()
planted.py:1: <module>: '_' -> *()
planted.py:2: <module>: log.append(NAME) -> pass
planted.py:2: <module>: NAME -> *()
"""
SORTED = """NAMES = sorted(names, key=len)
SIZE = len(names)
"""
UNSORTED = """planted.py:1: <module>: NAMES = sorted(names, key=len) -> pass
planted.py:1: <module>: sorted(names, key=len) -> list(names)
planted.py:1: <module>: names -> *()
planted.py:1: <module>: key=len -> **{}
planted.py:2: <module>: SIZE = len(names) -> pass
planted.py:2: <module>: names -> *()
"""
EXAMPLE = """@command(roles={Role.PC}, example={"on": True})
class Autoplay(Command):
    pass


other(example=True)
"""
ALL_BUT_THE_EXAMPLE = """planted.py:1: Autoplay: roles={Role.PC} -> **{}
planted.py:6: <module>: other(example=True) -> pass
planted.py:6: <module>: example=True -> **{}
planted.py:6: <module>: True -> False
"""


def test_each_argument_of_a_call_and_keyword_of_a_class_is_dropped(
    tmp_path: Path,
) -> None:
    assert every_change(tmp_path, ARGUMENTS) == ARGUMENTS_DROPPED


def test_a_method_call_whose_result_is_used_is_dropped_from_its_chain(
    tmp_path: Path,
) -> None:
    assert every_change(tmp_path, CHAIN) == CHAIN_CUT


def test_sorted_gives_back_a_list_of_what_it_sorts(tmp_path: Path) -> None:
    assert every_change(tmp_path, SORTED) == UNSORTED


def test_the_example_of_a_command_is_left_as_it_is(tmp_path: Path) -> None:
    assert every_change(tmp_path, EXAMPLE) == ALL_BUT_THE_EXAMPLE
