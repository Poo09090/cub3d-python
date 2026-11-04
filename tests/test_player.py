import math
from typing import cast

import pytest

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
