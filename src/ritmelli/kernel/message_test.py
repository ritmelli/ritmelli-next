import sys
from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest

from ritmelli.kernel import Message, message

TEXTS = """
["queue.play_failed"]
en = "Could not play {title}: {reason}"
pt = "Não deu para tocar {title}: {reason}"

["queue.refused"]
en = "the source refused it"
pt = "a fonte recusou"
"""


def test_a_message_takes_the_text_of_its_feature(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    feature = tmp_path / "planted_messages" / "features" / "queue"
    feature.mkdir(parents=True)
    (feature / "messages.toml").write_text(TEXTS, "utf-8")
    monkeypatch.setattr(sys, "path", [str(tmp_path), *sys.path])
    reason = message("planted_messages.features.queue.ops.drop", "queue.refused")
    failed = message(
        "planted_messages.features.queue.on_resolve_failed",
        "queue.play_failed",
        title="One",
        reason=reason,
    )
    assert reason == Message("queue.refused", {}, "the source refused it")
    assert failed == Message(
        "queue.play_failed",
        {"title": "One", "reason": reason},
        "Could not play One: the source refused it",
    )
    with pytest.raises(FrozenInstanceError):
        delattr(failed, "text")
