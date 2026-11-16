import pygame

from .player import Player
from .raycasting import cast_column
from .scene import Color, Direction, Scene

WIDTH = 960
HEIGHT = 600

WALL_COLORS: dict[Direction, Color] = {
    "NO": Color(205, 170, 125),
    "SO": Color(175, 145, 105),
    "WE": Color(190, 158, 116),
    "EA": Color(180, 150, 110),
}


def draw_frame(surface: pygame.Surface, scene: Scene, player: Player) -> None:
    width, height = surface.get_size()
    surface.fill(scene.ceiling.rgb(), (0, 0, width, height // 2))
    surface.fill(scene.floor.rgb(), (0, height // 2, width, height - height // 2))
    for column in range(width):
        hit = cast_column(scene, player, column, width)
        strip_height = int(height / hit.distance) if hit.distance > 0 else height
        top = height // 2 - strip_height // 2
        surface.fill(WALL_COLORS[hit.direction].rgb(), (column, top, 1, strip_height))
