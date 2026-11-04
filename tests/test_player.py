import math
from pathlib import Path
from typing import cast

import pytest

from cub3d.parser import parse_scene
from cub3d.player import Player
from cub3d.scene import START_VECTORS, Direction, Spawn


@pytest.mark.parametrize("direction", ["NO", "SO", "WE", "EA"])
def test_spawn_vectors(direction: str) -> None:
    player = Player.from_spawn(Spawn(4.5, 3.5, cast(Direction, direction)))
    dir_x, dir_y, plane_x, plane_y = START_VECTORS[cast(Direction, direction)]

    assert (player.x, player.y) == (4.5, 3.5)
    assert (player.dir_x, player.dir_y) == (dir_x, dir_y)
    assert (player.plane_x, player.plane_y) == (plane_x, plane_y)
    assert player.angle == pytest.approx(math.atan2(dir_y, dir_x))


def test_move_forward() -> None:
    scene = parse_scene(Path("maps/simple.cub"))
    player = Player.from_spawn(scene.spawn)

    player.move(0.1, scene, forward=1, right=0, turn=0)

    assert player.x == pytest.approx(4.5)
    assert player.y == pytest.approx(3.5 - 0.3)


def test_rotate_quarter_turn() -> None:
    player = Player.from_direction(4.5, 3.5, "NO")

    player.rotate(math.pi / 2)

    assert player.dir_x == pytest.approx(1.0)
    assert player.dir_y == pytest.approx(0.0, abs=1e-9)
    assert player.plane_x == pytest.approx(0.0, abs=1e-9)
    assert player.plane_y == pytest.approx(0.65)


def test_wall_stops_forward_move() -> None:
    scene = parse_scene(Path("maps/simple.cub"))
    player = Player.from_spawn(scene.spawn)
    player.x, player.y = 4.5, 1.5

    for _ in range(10):
        player.move(0.05, scene, forward=1, right=0, turn=0)

    assert player.y == pytest.approx(1.2)
    assert player.y > 1.0


def test_slides_along_wall() -> None:
    scene = parse_scene(Path("maps/simple.cub"))
    player = Player.from_spawn(scene.spawn)
    player.x, player.y = 4.5, 1.5

    for _ in range(10):
        player.move(0.05, scene, forward=1, right=1, turn=0)

    assert player.y == pytest.approx(1.2)
    assert player.x > 4.5


def test_long_step_does_not_teleport_through_wall() -> None:
    scene = parse_scene(Path("maps/simple.cub"))
    player = Player.from_spawn(scene.spawn)
    player.x, player.y = 4.5, 1.5

    player.move(1.0, scene, forward=1, right=0, turn=0)

    assert player.y == pytest.approx(1.5)
