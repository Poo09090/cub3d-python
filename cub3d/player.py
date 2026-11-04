import math
from dataclasses import dataclass

from .scene import START_VECTORS, Direction, Spawn


@dataclass
class Player:
    x: float
    y: float
    angle: float
    dir_x: float
    dir_y: float
    plane_x: float
    plane_y: float

    @classmethod
    def from_spawn(cls, spawn: Spawn) -> "Player":
        return cls.from_direction(spawn.x, spawn.y, spawn.direction)

    @classmethod
    def from_direction(cls, x: float, y: float, direction: Direction) -> "Player":
        dir_x, dir_y, plane_x, plane_y = START_VECTORS[direction]
        return cls(
            x=x,
            y=y,
            angle=math.atan2(dir_y, dir_x),
            dir_x=dir_x,
            dir_y=dir_y,
            plane_x=plane_x,
            plane_y=plane_y,
        )
