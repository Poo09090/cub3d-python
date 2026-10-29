from pathlib import Path

import pytest

from cub3d.exceptions import SceneFormatError
from cub3d.parser import _parse_color, _read_elements, _resolve_texture
from cub3d.scene import Color


def test_reads_elements_in_any_order() -> None:
    lines = [
        "C 150,190,230",
        "",
        "F 60,60,70",
        "SO textures/south.png",
        "NO textures/north.png",
        "EA textures/east.png",
        "WE textures/west.png",
        "111111",
    ]
    values, index = _read_elements(lines)
    assert values["C"] == ("150,190,230", 1)
    assert values["NO"] == ("textures/north.png", 5)
    assert index == 7


def test_element_twice() -> None:
    lines = ["NO textures/north.png", "NO textures/north.png", "SO x", "WE x", "EA x", "F 1,2,3"]
    with pytest.raises(SceneFormatError, match="задан дважды"):
        _read_elements(lines)


def test_unknown_element() -> None:
    with pytest.raises(SceneFormatError, match="неизвестный элемент"):
        _read_elements(["NO textures/north.png", "XX value"])


def test_missing_element() -> None:
    lines = ["NO textures/north.png", "SO textures/south.png", "WE textures/west.png"]
    with pytest.raises(SceneFormatError, match="нет элемента EA"):
        _read_elements(lines)


def test_map_before_elements() -> None:
    with pytest.raises(SceneFormatError, match="карта начинается раньше"):
        _read_elements(["NO textures/north.png", "111111"])


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("60,60,70", Color(60, 60, 70)),
        (" 1 , 2 ,3 ", Color(1, 2, 3)),
        ("0,0,0", Color(0, 0, 0)),
        ("255,255,255", Color(255, 255, 255)),
    ],
)
def test_color_valid(raw: str, expected: Color) -> None:
    assert _parse_color("F", raw, 1) == expected


@pytest.mark.parametrize("raw", ["60,60", "60,60,70,80", "60 60 70", "256,1,1", "-1,0,0", ""])
def test_color_invalid(raw: str) -> None:
    with pytest.raises(SceneFormatError, match="строка 3"):
        _parse_color("F", raw, 3)


def test_texture_not_found() -> None:
    with pytest.raises(SceneFormatError, match="не найдена"):
        _resolve_texture(Path("maps/simple.cub"), "textures/none.png", 2)


def test_texture_relative_to_scene(tmp_path: Path) -> None:
    scene = tmp_path / "maps" / "test.cub"
    scene.parent.mkdir()
    scene.write_text("", encoding="utf-8")
    texture = scene.parent / "wall.png"
    texture.write_bytes(b"png")
    assert _resolve_texture(scene, "wall.png", 1) == texture
