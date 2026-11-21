import pygame

from .player import Player
from .raycasting import cast_column
from .scene import Direction, Scene

WIDTH = 960
HEIGHT = 600


def draw_frame(
    surface: pygame.Surface,
    scene: Scene,
    player: Player,
    textures: dict[Direction, list[pygame.Surface]],
) -> None:
    width, height = surface.get_size()
    surface.fill(scene.ceiling.rgb(), (0, 0, width, height // 2))
    surface.fill(scene.floor.rgb(), (0, height // 2, width, height - height // 2))
    for column in range(width):
        hit = cast_column(scene, player, column, width)
        strip_height = max(1, int(height / hit.distance))
        top = height // 2 - strip_height // 2
        texture_column = textures[hit.direction][hit.texture_column]
        strip = pygame.transform.scale(texture_column, (1, strip_height))
        surface.blit(strip, (column, top))
