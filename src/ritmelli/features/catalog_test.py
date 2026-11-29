from string import Formatter

import pytest

import ritmelli.features
from ritmelli.kernel.command import discover
from ritmelli.kernel.contract import contract
from ritmelli.transports.contract import catalog

FIX = (
    "the catalog changed. A new or changed command or field goes first in a PR of"
    " Kind: catalog. Run: uv run python -m ritmelli.app --contract --catalog catalog"
)
VALUES = ("name", "title", "given")
OUTSIDE = "detail"
FREE = (
    "each {param} above can hold free text, whose English comes out in the pt."
    " A {param} is one of three. A value that does not translate, such as a"
    " number, a name or a title: call it name, title or given, or add its name to"
    " VALUES in src/ritmelli/features/catalog_test.py, which is core. Another message:"
    " pass message(...) of a key named <key>.<param>.<case>, with an en and a pt. The"
    " text of an error from outside the app, such as a source or an executor: pass it"
    " as detail, which the en shows and the pt never does."
)


def test_the_commands_and_the_fields_are_the_frozen_names_of_the_catalog(
    pytestconfig: pytest.Config,
) -> None:
    folder = pytestconfig.rootpath / "catalog"
    frozen = {toml.stem: toml.read_text("utf-8") for toml in folder.glob("*.toml")}
    assert catalog(contract(discover(ritmelli.features))) == frozen, FIX


def test_a_param_of_a_message_is_a_value_another_message_or_an_outside_detail() -> None:
    messages = contract(discover(ritmelli.features))["messages"]
    seen = [
        (key, language, name)
        for key, about in sorted(messages.items())
        for language in ("en", "pt")
        for _, name, _, _ in Formatter().parse(about[language])
        if name
    ]
    free = [
        f"{key} {language}: {{{name}}}"
        for key, language, name in seen
        if not (
            name in VALUES
            or (name, language) == (OUTSIDE, "en")
            or any(each.startswith(f"{key}.{name}.") for each in messages)
        )
    ]
    assert seen
    assert free == [], "\n".join([*free, FREE])
