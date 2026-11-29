import pytest

import ritmelli.features
from ritmelli.kernel.command import discover
from ritmelli.kernel.contract import contract
from ritmelli.transports.contract import catalog

FIX = (
    "the catalog changed. A new or changed command or field goes first in a PR of"
    " Kind: catalog. Run: uv run python -m ritmelli.app --contract --catalog catalog"
)


def test_the_commands_and_the_fields_are_the_frozen_names_of_the_catalog(
    pytestconfig: pytest.Config,
) -> None:
    folder = pytestconfig.rootpath / "catalog"
    frozen = {toml.stem: toml.read_text("utf-8") for toml in folder.glob("*.toml")}
    assert catalog(contract(discover(ritmelli.features))) == frozen, FIX
