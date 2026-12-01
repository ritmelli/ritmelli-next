import json
from pathlib import Path

from ritmelli.storage.window import opened, saved


def test_the_five_go_both_ways_with_the_file_of_v0_7_0(tmp_path: Path) -> None:
    folder = tmp_path / "Ritmelli"
    target = folder / "janela.json"
    saved(folder, {"width": 1024, "height": 700, "x": 30, "y": 40, "maximized": False})
    assert json.loads(target.read_bytes()) == {
        "largura": 1024,
        "altura": 700,
        "x": 30,
        "y": 40,
        "maximizada": False,
    }
    target.write_bytes(
        b'{\r\n "largura": 1280,\r\n "altura": 820,\r\n "x": -8,\r\n "y": 0,\r\n'
        b' "maximizada": true\r\n}'
    )
    assert opened(folder) == {
        "width": 1280,
        "height": 820,
        "x": -8,
        "y": 0,
        "maximized": True,
    }


def test_a_value_of_another_type_is_left_out_and_the_rest_stays(
    tmp_path: Path,
) -> None:
    (tmp_path / "janela.json").write_bytes(
        b'{"largura": 1280, "altura": "820", "x": true, "maximizada": 1}'
    )
    assert opened(tmp_path) == {"width": 1280}


def test_a_missing_or_cut_file_and_one_that_is_not_an_object_give_nothing(
    tmp_path: Path,
) -> None:
    target = tmp_path / "janela.json"
    assert opened(tmp_path) == {}
    target.write_bytes(b'{"largura": 12')
    assert opened(tmp_path) == {}
    target.write_bytes(b"[1280, 820]")
    assert opened(tmp_path) == {}


def test_saved_and_opened_again_gives_the_same_and_an_unknown_key_stays(
    tmp_path: Path,
) -> None:
    target = tmp_path / "janela.json"
    target.write_bytes(
        b'{"largura": 1280, "altura": 820, "x": 10, "y": 20, "maximizada": false,'
        b' "zoom": [1, "two"]}'
    )
    window = {"width": 1024, "height": 700, "maximized": True}
    saved(tmp_path, window)
    assert opened(tmp_path) == window
    assert json.loads(target.read_bytes())["zoom"] == [1, "two"]
