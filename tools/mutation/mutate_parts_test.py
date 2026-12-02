from pathlib import Path

from mutate_test import every_change

PATTERNS = r"""SEPARATOR = re.compile(r"\s[-\u2014]\s|\|")
VERSION = re.compile(r"\b(?:live|remix|8d)\b")
SWAPPED = re.sub("x|[^y]|[^)z]", "a|b", TEXT)
OTHER = other("a|b")
NAMED = re.compile(PATTERN)
"""
PATTERN_PARTS = r"""planted.py:1: <module>: SEPARATOR = re.compile('\\s[-\\u2014]\\s|\\|') -> pass
planted.py:1: <module>: re.compile('\\s[-\\u2014]\\s|\\|') -> re
planted.py:1: <module>: '\\s[-\\u2014]\\s|\\|' -> *()
planted.py:1: <module>: '\\s[-\\u2014]\\s|\\|' -> '\\s[\\u2014]\\s|\\|'
planted.py:1: <module>: '\\s[-\\u2014]\\s|\\|' -> '\\s[-]\\s|\\|'
planted.py:1: <module>: '\\s[-\\u2014]\\s|\\|' -> '\\|'
planted.py:1: <module>: '\\s[-\\u2014]\\s|\\|' -> '\\s[-\\u2014]\\s'
planted.py:2: <module>: VERSION = re.compile('\\b(?:live|remix|8d)\\b') -> pass
planted.py:2: <module>: re.compile('\\b(?:live|remix|8d)\\b') -> re
planted.py:2: <module>: '\\b(?:live|remix|8d)\\b' -> *()
planted.py:2: <module>: '\\b(?:live|remix|8d)\\b' -> '\\b(?:remix|8d)\\b'
planted.py:2: <module>: '\\b(?:live|remix|8d)\\b' -> '\\b(?:live|8d)\\b'
planted.py:2: <module>: '\\b(?:live|remix|8d)\\b' -> '\\b(?:live|remix)\\b'
planted.py:3: <module>: SWAPPED = re.sub('x|[^y]|[^)z]', 'a|b', TEXT) -> pass
planted.py:3: <module>: re.sub('x|[^y]|[^)z]', 'a|b', TEXT) -> re
planted.py:3: <module>: 'x|[^y]|[^)z]' -> *()
planted.py:3: <module>: 'x|[^y]|[^)z]' -> 'x|[^y]|[^z]'
planted.py:3: <module>: 'x|[^y]|[^)z]' -> 'x|[^y]|[^)]'
planted.py:3: <module>: 'x|[^y]|[^)z]' -> '[^y]|[^)z]'
planted.py:3: <module>: 'x|[^y]|[^)z]' -> 'x|[^)z]'
planted.py:3: <module>: 'x|[^y]|[^)z]' -> 'x|[^y]'
planted.py:3: <module>: 'a|b' -> *()
planted.py:3: <module>: TEXT -> *()
planted.py:4: <module>: OTHER = other('a|b') -> pass
planted.py:4: <module>: 'a|b' -> *()
planted.py:5: <module>: NAMED = re.compile(PATTERN) -> pass
planted.py:5: <module>: re.compile(PATTERN) -> re
planted.py:5: <module>: PATTERN -> *()
"""
TUPLES = """ROWS = (("a", "A"), ("b", "B"))
REALS = [name for name in (NEW, "")]
first, second = ROWS
PICKED = [first, second]
TYPED = dict[str, int]
"""
TUPLE_ITEMS = """planted.py:1: <module>: ROWS = (('a', 'A'), ('b', 'B')) -> pass
planted.py:1: <module>: (('a', 'A'), ('b', 'B')) -> (('b', 'B'),)
planted.py:1: <module>: (('a', 'A'), ('b', 'B')) -> (('a', 'A'),)
planted.py:1: <module>: ('a', 'A') -> ('A',)
planted.py:1: <module>: ('a', 'A') -> ('a',)
planted.py:1: <module>: ('b', 'B') -> ('B',)
planted.py:1: <module>: ('b', 'B') -> ('b',)
planted.py:2: <module>: REALS = [name for name in (NEW, '')] -> pass
planted.py:2: <module>: (NEW, '') -> ('',)
planted.py:2: <module>: (NEW, '') -> (NEW,)
planted.py:3: <module>: first, second = ROWS -> pass
planted.py:4: <module>: PICKED = [first, second] -> pass
planted.py:5: <module>: TYPED = dict[str, int] -> pass
"""
CASES = """match deck:
    case Deck(1, starting=True, anchor=Anchor(seconds=start)) if start > 60:
        pass
    case {'kind': str(kind), 'size': size, **rest}:
        pass"""
CASE_PARTS = f"""planted.py:1: <module>: {CASES} -> pass
planted.py:2: <module>: Deck(1, starting=True, anchor=Anchor(seconds=start)) -> Deck(1, anchor=Anchor(seconds=start))
planted.py:2: <module>: Deck(1, starting=True, anchor=Anchor(seconds=start)) -> Deck(1, starting=True)
planted.py:2: <module>: 1 -> 2
planted.py:2: <module>: Anchor(seconds=start) -> Anchor()
planted.py:2: <module>: start > 60 -> True
planted.py:2: <module>: start > 60 -> start >= 60
planted.py:2: <module>: 60 -> 61
planted.py:4: <module>: {{'kind': str(kind), 'size': size, **rest}} -> {{'size': size, **rest}}
planted.py:4: <module>: {{'kind': str(kind), 'size': size, **rest}} -> {{'kind': str(kind), **rest}}
"""


def test_each_alternative_and_class_member_of_a_pattern_given_to_re_is_dropped(
    tmp_path: Path,
) -> None:
    assert every_change(tmp_path, PATTERNS) == PATTERN_PARTS


def test_each_item_of_a_tuple_that_is_read_is_dropped_whatever_it_holds(
    tmp_path: Path,
) -> None:
    assert every_change(tmp_path, TUPLES) == TUPLE_ITEMS


def test_each_named_part_of_a_case_pattern_and_its_guard_is_dropped(
    tmp_path: Path,
) -> None:
    assert every_change(tmp_path, CASES) == CASE_PARTS
