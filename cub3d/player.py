import math
from dataclasses import dataclass
from typing import Final

from .scene import START_VECTORS, Direction, Scene, Spawn

SPEED: Final = 3.0
TURN_SPEED: Final = math.radians(90.0)
MARGIN: Final = 0.2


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

    def rotate(self, angle: float) -> None:
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)
        dir_x = self.dir_x * cos_a - self.dir_y * sin_a
        dir_y = self.dir_x * sin_a + self.dir_y * cos_a
        plane_x = self.plane_x * cos_a - self.plane_y * sin_a
        plane_y = self.plane_x * sin_a + self.plane_y * cos_a
        self.dir_x = dir_x
        self.dir_y = dir_y
        self.plane_x = plane_x
        self.plane_y = plane_y
        self.angle = math.atan2(self.dir_y, self.dir_x)

    def move(self, dt: float, scene: Scene, forward: float, right: float, turn: float) -> None:
        self.rotate(turn * TURN_SPEED * dt)
        step = SPEED * dt
        dx = (self.dir_x * forward + self.plane_x * right) * step
        dy = (self.dir_y * forward + self.plane_y * right) * step
        self._slide(scene, dx, dy)

    def _slide(self, scene: Scene, dx: float, dy: float) -> None:
        if self._fits(scene, self.x + dx, self.y):
            self.x += dx
        if self._fits(scene, self.x, self.y + dy):
            self.y += dy

    def _fits(self, scene: Scene, x: float, y: float) -> bool:
        for probe_x in (x - MARGIN, x + MARGIN):
            for probe_y in (y - MARGIN, y + MARGIN):
                if scene.is_wall(int(probe_x), int(probe_y)):
                    return False
        return True
