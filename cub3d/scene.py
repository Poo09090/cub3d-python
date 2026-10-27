import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Literal

Direction = Literal["N", "S", "E", "W"]

WALL: Final = "1"
FLOOR: Final = "0"
VOID: Final = " "
PLAYER_CHARS: Final = "NSEW"
MAP_CHARS_RE: Final = re.compile(r"^[01NSEW ]+$")

START_VECTORS: Final[dict[Direction, tuple[float, float, float, float]]] = {
    "N": (0.0, -1.0, 0.65, 0.0),
    "S": (0.0, 1.0, -0.65, 0.0),
    "E": (1.0, 0.0, 0.0, 0.65),
    "W": (-1.0, 0.0, 0.0, -0.65),
}


@dataclass(frozen=True)
class Color:
    r: int
    g: int
    b: int

    def rgb(self) -> tuple[int, int, int]:
        return (self.r, self.g, self.b)


@dataclass(frozen=True)
class Spawn:
    x: float
    y: float
    direction: Direction


@dataclass(frozen=True)
class Scene:
    width: int
    height: int
    cells: tuple[tuple[str, ...], ...]
    textures: Mapping[Direction, Path]
    floor: Color
    ceiling: Color
    spawn: Spawn

    def cell(self, x: int, y: int) -> str:
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.cells[y][x]
        return VOID

    def is_wall(self, x: int, y: int) -> bool:
        return self.cell(x, y) == WALL

    def is_passable(self, x: int, y: int) -> bool:
        return self.cell(x, y) == FLOOR
