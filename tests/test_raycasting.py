from pathlib import Path

import pytest

from cub3d.parser import parse_scene
from cub3d.player import Player
from cub3d.raycasting import cast_column, cast_ray
from cub3d.scene import Color, Scene, Spawn


def box_scene() -> Scene:
    cells = (
        ("1", "1", "1", "1", "1"),
        ("1", "0", "0", "0", "1"),
        ("1", "0", "0", "0", "1"),
        ("1", "0", "0", "0", "1"),
        ("1", "1", "1", "1", "1"),
    )
    return Scene(
        width=5,
        height=5,
        cells=cells,
        textures={},
        floor=Color(0, 0, 0),
        ceiling=Color(0, 0, 0),
        spawn=Spawn(2.5, 2.5, "EA"),
    )


def test_center_ray_hits_north_wall() -> None:
    scene = parse_scene(Path("maps/simple.cub"))
    player = Player.from_spawn(scene.spawn)

    hit = cast_ray(scene, player, 0.0)

    assert hit.distance == pytest.approx(2.5)
    assert hit.side == 1
    assert hit.direction == "NO"


def test_east_wall_hit_and_mirror() -> None:
    scene = box_scene()
    player = Player.from_direction(2.5, 2.5, "EA")

    hit = cast_column(scene, player, 1, 2)

    assert hit.distance == pytest.approx(1.5)
    assert hit.side == 0
    assert hit.direction == "EA"


def test_west_texture_column_mirrored() -> None:
    scene = box_scene()
    player = Player.from_direction(2.5, 2.5, "EA")

    forward = cast_ray(scene, player, 0.0)
    backward = cast_ray(scene, player, 0.999)

    assert forward.direction == "EA"
    assert backward.direction == "EA"
    assert 0 <= forward.texture_column < 64
    assert 0 <= backward.texture_column < 64
    assert forward.texture_column != backward.texture_column


def test_south_and_west_directions() -> None:
    scene = box_scene()

    south = cast_ray(scene, Player.from_direction(2.5, 2.5, "SO"), 0.0)
    west = cast_ray(scene, Player.from_direction(2.5, 2.5, "WE"), 0.0)

    assert south.direction == "SO"
    assert south.side == 1
    assert west.direction == "WE"
    assert west.side == 0


@pytest.mark.parametrize("camera_x", [-0.9, -0.5, 0.0, 0.5, 0.9])
def test_flat_wall_distance_is_constant(camera_x: float) -> None:
    scene = box_scene()
    player = Player.from_direction(2.5, 2.5, "EA")

    hit = cast_ray(scene, player, camera_x)

    assert hit.distance == pytest.approx(1.5)
    assert hit.direction == "EA"


def test_texture_columns_cover_whole_texture() -> None:
    scene = box_scene()
    player = Player.from_direction(2.5, 2.5, "EA")

    columns = {cast_column(scene, player, column, 64).texture_column for column in range(64)}

    assert min(columns) <= 3
    assert max(columns) >= 60


def test_maze_rays_hit_inside_map() -> None:
    scene = parse_scene(Path("maps/maze.cub"))
    player = Player.from_spawn(scene.spawn)

    for column in range(0, scene.width, 3):
        hit = cast_column(scene, player, column, scene.width)
        assert 0 < hit.distance <= max(scene.width, scene.height) + 1
