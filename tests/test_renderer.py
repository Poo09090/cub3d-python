from pathlib import Path

import pygame
import pytest

from cub3d.game import Game
from cub3d.parser import parse_scene
from cub3d.player import Player
from cub3d.renderer import (
    MINIMAP_CELL,
    MINIMAP_FLOOR,
    MINIMAP_MARGIN,
    MINIMAP_PLAYER,
    MINIMAP_WALL,
    draw_frame,
    draw_minimap,
    shade_factor,
)
from cub3d.scene import Scene
from cub3d.textures import load_textures


@pytest.fixture
def scene() -> Scene:
    pygame.display.set_mode((1, 1))
    return parse_scene(Path("maps/simple.cub"))


def wall_pixels(surface: pygame.Surface, scene: Scene, column: int) -> int:
    background = {scene.floor.rgb(), scene.ceiling.rgb()}
    return sum(
        1 for y in range(surface.get_height()) if surface.get_at((column, y))[:3] not in background
    )


def test_floor_and_ceiling_fill_screen(scene: Scene) -> None:
    pygame.display.set_mode((1, 1))
    textures = load_textures(scene)
    player = Player.from_spawn(scene.spawn)
    surface = pygame.Surface((96, 60))

    draw_frame(surface, scene, player, textures)

    assert surface.get_at((48, 0))[:3] == scene.ceiling.rgb()
    assert surface.get_at((48, 59))[:3] == scene.floor.rgb()


def test_wall_strip_in_center(scene: Scene) -> None:
    pygame.display.set_mode((1, 1))
    textures = load_textures(scene)
    player = Player.from_spawn(scene.spawn)
    surface = pygame.Surface((96, 60))

    draw_frame(surface, scene, player, textures)

    assert wall_pixels(surface, scene, 48) > 0
    assert surface.get_at((48, 2))[:3] == scene.ceiling.rgb()
    assert surface.get_at((48, 57))[:3] == scene.floor.rgb()


def test_same_wall_texture_columns_differ(scene: Scene) -> None:
    pygame.display.set_mode((1, 1))
    textures = load_textures(scene)
    player = Player.from_spawn(scene.spawn)
    surface = pygame.Surface((96, 60))

    draw_frame(surface, scene, player, textures)

    middle = {surface.get_at((95 // 2, y))[:3] for y in range(60) if y in (25, 26, 27, 28)}
    assert len(middle) > 1


def test_closer_wall_looks_taller(scene: Scene) -> None:
    pygame.display.set_mode((1, 1))
    textures = load_textures(scene)
    surface = pygame.Surface((96, 60))
    near = Player.from_spawn(scene.spawn)
    near.x, near.y = 4.5, 1.5
    far = Player.from_spawn(scene.spawn)

    draw_frame(surface, scene, near, textures)
    near_height = wall_pixels(surface, scene, 48)
    draw_frame(surface, scene, far, textures)
    far_height = wall_pixels(surface, scene, 48)

    assert near_height > far_height


def test_minimap_draws_walls_floor_and_player(scene: Scene) -> None:
    pygame.display.set_mode((1, 1))
    player = Player.from_spawn(scene.spawn)
    surface = pygame.Surface((960, 600))

    draw_minimap(surface, scene, player)

    margin = MINIMAP_MARGIN
    assert surface.get_at((margin + 2, margin + 2))[:3] == MINIMAP_WALL
    assert surface.get_at((margin + 2 * 8 + 4, margin + 2 * 8 + 4))[:3] == MINIMAP_FLOOR
    player_pixel = (margin + int(player.x * MINIMAP_CELL), margin + int(player.y * MINIMAP_CELL))
    assert surface.get_at(player_pixel)[:3] == MINIMAP_PLAYER


def test_shading_fades_with_distance() -> None:
    assert shade_factor(1.0, 0) > shade_factor(5.0, 0)
    assert shade_factor(3.0, 1) < shade_factor(3.0, 0)


def test_shading_can_be_toggled(scene: Scene) -> None:
    pygame.display.set_mode((1, 1))
    textures = load_textures(scene)
    player = Player.from_spawn(scene.spawn)
    lit = pygame.Surface((96, 60))
    dark = pygame.Surface((96, 60))

    draw_frame(lit, scene, player, textures, shading=False)
    draw_frame(dark, scene, player, textures, shading=True)

    assert wall_pixels(lit, scene, 48) > 0
    lit_column = [lit.get_at((48, y))[:3] for y in range(60)]
    dark_column = [dark.get_at((48, y))[:3] for y in range(60)]
    assert sum(a > b for one, two in zip(lit_column, dark_column) for a, b in zip(one, two)) > 50


def test_shading_toggle_key() -> None:
    pygame.display.set_mode((1, 1))
    scene = parse_scene(Path("maps/simple.cub"))
    game = Game(scene, width=64, height=40)

    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_f))
    game.handle_events()

    assert not game.shading
