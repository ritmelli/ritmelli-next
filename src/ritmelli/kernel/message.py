import tomllib
from collections.abc import Mapping
from dataclasses import dataclass
from importlib.resources import files


@dataclass(frozen=True)
class Message:
    key: str
    params: Mapping[str, "str | Message"]
    text: str


def message(module: str, key: str, /, **params: str | Message) -> Message:
    feature = ".".join(module.split(".")[:3])
    toml = files(feature).joinpath("messages.toml").read_text("utf-8")
    english: str = tomllib.loads(toml)[key]["en"]
    texts = {
        name: value.text if isinstance(value, Message) else value
        for name, value in params.items()
    }
    return Message(key, params, english.format(**texts))
