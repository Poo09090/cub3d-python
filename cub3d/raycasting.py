import math
from dataclasses import dataclass

from .player import Player
from .scene import Direction, Scene

TEXTURE_SIZE = 64


@dataclass(frozen=True)
class RayHit:
    distance: float
    side: int
    texture_column: int
    direction: Direction


def cast_ray(scene: Scene, player: Player, camera_x: float) -> RayHit:
    ray_x = player.dir_x + player.plane_x * camera_x
    ray_y = player.dir_y + player.plane_y * camera_x
    map_x = int(player.x)
    map_y = int(player.y)
    delta_x = abs(1.0 / ray_x) if ray_x != 0 else math.inf
    delta_y = abs(1.0 / ray_y) if ray_y != 0 else math.inf
    if ray_x < 0:
        step_x = -1
        side_dist_x = (player.x - map_x) * delta_x
    else:
        step_x = 1
        side_dist_x = (map_x + 1.0 - player.x) * delta_x
    if ray_y < 0:
        step_y = -1
        side_dist_y = (player.y - map_y) * delta_y
    else:
        step_y = 1
        side_dist_y = (map_y + 1.0 - player.y) * delta_y

    while True:
        if side_dist_x < side_dist_y:
            side_dist_x += delta_x
            map_x += step_x
            side = 0
        else:
            side_dist_y += delta_y
            map_y += step_y
            side = 1
        if scene.is_wall(map_x, map_y):
            break

    distance = side_dist_x - delta_x if side == 0 else side_dist_y - delta_y
    wall_x = player.y + distance * ray_y if side == 0 else player.x + distance * ray_x
    wall_x -= math.floor(wall_x)
    texture_column = int(wall_x * TEXTURE_SIZE)
    if (side == 0 and ray_x > 0) or (side == 1 and ray_y < 0):
        texture_column = TEXTURE_SIZE - 1 - texture_column
    return RayHit(distance, side, texture_column, _facing(side, ray_x, ray_y))


def cast_column(scene: Scene, player: Player, column: int, width: int) -> RayHit:
    camera_x = 2.0 * column / width - 1.0
    return cast_ray(scene, player, camera_x)


def _facing(side: int, ray_x: float, ray_y: float) -> Direction:
    if side == 0:
        return "EA" if ray_x > 0 else "WE"
    return "SO" if ray_y > 0 else "NO"
