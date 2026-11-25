import pygame

from .player import Player
from .raycasting import cast_column
from .scene import Direction, Scene

WIDTH = 960
HEIGHT = 600
SHADOW_FALLOFF = 0.12
SIDE_DARKEN = 0.75


def draw_frame(
    surface: pygame.Surface,
    scene: Scene,
    player: Player,
    textures: dict[Direction, list[pygame.Surface]],
    shading: bool = True,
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
        if shading:
            shade = int(255 * shade_factor(hit.distance, hit.side))
            strip.fill((shade, shade, shade), special_flags=pygame.BLEND_MULT)
        surface.blit(strip, (column, top))


MINIMAP_CELL = 8
MINIMAP_MARGIN = 12
MINIMAP_WALL = (40, 40, 40)
MINIMAP_FLOOR = (210, 210, 210)
MINIMAP_PLAYER = (230, 40, 40)


def draw_minimap(surface: pygame.Surface, scene: Scene, player: Player) -> None:
    left = MINIMAP_MARGIN
    top = MINIMAP_MARGIN
    for line in range(scene.height):
        for column in range(scene.width):
            if scene.cell(column, line) == "1":
                color = MINIMAP_WALL
            else:
                color = MINIMAP_FLOOR
            surface.fill(
                color,
                (
                    left + column * MINIMAP_CELL,
                    top + line * MINIMAP_CELL,
                    MINIMAP_CELL,
                    MINIMAP_CELL,
                ),
            )
    pygame.draw.circle(
        surface,
        MINIMAP_PLAYER,
        (left + int(player.x * MINIMAP_CELL), top + int(player.y * MINIMAP_CELL)),
        3,
    )


def shade_factor(distance: float, side: int) -> float:
    factor = 1.0 / (1.0 + SHADOW_FALLOFF * distance)
    if side == 1:
        factor *= SIDE_DARKEN
    return factor
