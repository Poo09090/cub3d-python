from pathlib import Path

import pytest

from cub3d.exceptions import SceneFormatError
from cub3d.parser import _parse_color, _read_elements, _resolve_texture, parse_scene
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


def test_parse_simple_map() -> None:
    scene = parse_scene(Path("maps/simple.cub"))

    assert (scene.width, scene.height) == (10, 8)
    assert scene.spawn.direction == "NO"
    assert (scene.spawn.x, scene.spawn.y) == (4.5, 3.5)
    assert scene.floor == Color(60, 60, 70)
    assert scene.ceiling == Color(150, 190, 230)
    assert scene.textures["NO"].name == "north.png"
    assert all(path.is_file() for path in scene.textures.values())


def test_player_cell_becomes_floor() -> None:
    scene = parse_scene(Path("maps/simple.cub"))

    assert scene.cell(4, 3) == "0"
    assert scene.is_wall(0, 0)


def test_shuffled_elements_and_blank_lines(tmp_path: Path) -> None:
    (tmp_path / "textures").mkdir()
    for name in ("north", "south", "west", "east"):
        (tmp_path / "textures" / f"{name}.png").write_bytes(b"png")
    scene_path = tmp_path / "shuffled.cub"
    scene_path.write_text(
        "C 10,20,30\n"
        "\n"
        "EA textures/east.png\n"
        "NO textures/north.png\n"
        "F 1,2,3\n"
        "WE textures/west.png\n"
        "SO textures/south.png\n"
        "11111\n"
        "10001\n"
        "10S01\n"
        "11111\n"
        "\n",
        encoding="utf-8",
    )

    scene = parse_scene(scene_path)

    assert scene.ceiling == Color(10, 20, 30)
    assert scene.floor == Color(1, 2, 3)
    assert (scene.width, scene.height) == (5, 4)
    assert scene.spawn.direction == "SO"
    assert scene.cell(2, 2) == "0"


def test_map_without_player(tmp_path: Path) -> None:
    scene_path = _write_scene(tmp_path, ["111", "101", "111"])
    with pytest.raises(SceneFormatError, match="в карте нет игрока"):
        parse_scene(scene_path)


def test_two_players(tmp_path: Path) -> None:
    scene_path = _write_scene(tmp_path, ["1111", "1N01", "10S1", "1111"])
    with pytest.raises(SceneFormatError, match="второй игрок"):
        parse_scene(scene_path)


def test_floor_on_edge(tmp_path: Path) -> None:
    scene_path = _write_scene(tmp_path, ["1111", "0001", "10N1", "1111"])
    with pytest.raises(SceneFormatError, match="на краю карты"):
        parse_scene(scene_path)


def test_void_next_to_floor(tmp_path: Path) -> None:
    scene_path = _write_scene(tmp_path, ["1111", "1 N1", "1111"])
    with pytest.raises(SceneFormatError, match="граничит с пустотой"):
        parse_scene(scene_path)


def test_empty_line_inside_map(tmp_path: Path) -> None:
    scene_path = _write_scene(tmp_path, ["1111", "10N1", "", "1111"])
    with pytest.raises(SceneFormatError, match="пустая строка внутри карты"):
        parse_scene(scene_path)


def test_invalid_map_char(tmp_path: Path) -> None:
    scene_path = _write_scene(tmp_path, ["1111", "1N21", "1111"])
    with pytest.raises(SceneFormatError, match="колонка 3: недопустимый символ '2' в карте"):
        parse_scene(scene_path)


def _write_scene(tmp_path: Path, rows: list[str]) -> Path:
    (tmp_path / "textures").mkdir(exist_ok=True)
    for name in ("north", "south", "west", "east"):
        (tmp_path / "textures" / f"{name}.png").write_bytes(b"png")
    scene_path = tmp_path / "scene.cub"
    header = (
        "NO textures/north.png\n"
        "SO textures/south.png\n"
        "WE textures/west.png\n"
        "EA textures/east.png\n"
        "F 0,0,0\n"
        "C 255,255,255\n"
    )
    scene_path.write_text(header + "\n".join(rows) + "\n", encoding="utf-8")
    return scene_path


@pytest.mark.parametrize(
    ("name", "message"),
    [
        ("missing_element.cub", "карта начинается раньше, чем задан элемент WE"),
        ("duplicate_element.cub", "элемент F задан дважды"),
        ("bad_color.cub", "цвет C выходит за пределы 0..255"),
        ("missing_texture.cub", "текстура ../../textures/nope.png не найдена"),
        ("no_player.cub", "в карте нет игрока"),
        ("two_players.cub", "второй игрок"),
        ("open_map.cub", "на краю карты"),
        ("bad_char.cub", "недопустимый символ '2' в карте"),
    ],
)
def test_rejected_maps(name: str, message: str) -> None:
    with pytest.raises(SceneFormatError, match=message):
        parse_scene(Path("maps/bad") / name)
