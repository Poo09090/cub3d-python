from pathlib import Path

import pygame

from cub3d.parser import parse_scene
from cub3d.player import Player
from cub3d.renderer import WALL_COLORS, draw_frame
from cub3d.scene import Color, Scene, Spawn


def box_scene() -> Scene:
    cells = tuple(
        tuple("1" if line in (0, 4) or column in (0, 4) else "0" for column in range(5))
        for line in range(5)
    )
    return Scene(
        width=5,
        height=5,
        cells=cells,
        textures={},
        floor=Color(60, 60, 70),
        ceiling=Color(150, 190, 230),
        spawn=Spawn(2.5, 2.5, "EA"),
    )


def test_floor_and_ceiling_fill_screen() -> None:
    scene = box_scene()
    player = Player.from_direction(2.5, 2.5, "EA")
    surface = pygame.Surface((96, 60))

    draw_frame(surface, scene, player)

    assert surface.get_at((0, 0))[:3] == scene.ceiling.rgb()
    assert surface.get_at((0, 59))[:3] == scene.floor.rgb()


def test_wall_strip_in_center() -> None:
    scene = box_scene()
    player = Player.from_direction(2.5, 2.5, "EA")
    surface = pygame.Surface((96, 60))

    draw_frame(surface, scene, player)

    assert surface.get_at((48, 30))[:3] == WALL_COLORS["EA"].rgb()
    assert surface.get_at((48, 2))[:3] == scene.ceiling.rgb()
    assert surface.get_at((48, 57))[:3] == scene.floor.rgb()


def test_closer_wall_looks_taller() -> None:
    scene = parse_scene(Path("maps/simple.cub"))
    surface = pygame.Surface((96, 60))
    near = Player.from_spawn(scene.spawn)
    near.x, near.y = 4.5, 1.5
    far = Player.from_spawn(scene.spawn)

    draw_frame(surface, scene, near)
    wall_pixels_near = sum(
        1 for y in range(60) if surface.get_at((48, y))[:3] == WALL_COLORS["NO"].rgb()
    )
    draw_frame(surface, scene, far)
    wall_pixels_far = sum(
        1 for y in range(60) if surface.get_at((48, y))[:3] == WALL_COLORS["NO"].rgb()
    )

    assert wall_pixels_near > wall_pixels_far
