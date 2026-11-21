import pygame

from .raycasting import TEXTURE_SIZE
from .scene import Direction, Scene


def load_texture(path: str) -> pygame.Surface:
    surface = pygame.image.load(path).convert()
    if surface.get_size() != (TEXTURE_SIZE, TEXTURE_SIZE):
        surface = pygame.transform.scale(surface, (TEXTURE_SIZE, TEXTURE_SIZE))
    return surface


def slice_columns(surface: pygame.Surface) -> list[pygame.Surface]:
    return [
        pygame.transform.scale(surface.subsurface((column, 0, 1, TEXTURE_SIZE)), (1, TEXTURE_SIZE))
        for column in range(TEXTURE_SIZE)
    ]


def load_textures(scene: Scene) -> dict[Direction, list[pygame.Surface]]:
    return {
        direction: slice_columns(load_texture(str(path)))
        for direction, path in scene.textures.items()
    }
