from pathlib import Path

import pygame
import pytest

from cub3d.parser import parse_scene
from cub3d.raycasting import TEXTURE_SIZE
from cub3d.textures import load_texture, load_textures, slice_columns


@pytest.fixture(autouse=True)
def display() -> None:
    pygame.display.set_mode((1, 1))


def test_load_texture_size() -> None:
    surface = load_texture("textures/north.png")

    assert surface.get_size() == (TEXTURE_SIZE, TEXTURE_SIZE)


def test_slice_columns_keeps_pixels() -> None:
    surface = load_texture("textures/east.png")

    columns = slice_columns(surface)

    assert len(columns) == TEXTURE_SIZE
    assert all(column.get_size() == (1, TEXTURE_SIZE) for column in columns)
    for index in (0, 17, 63):
        assert columns[index].get_at((0, 5)) == surface.get_at((index, 5))


def test_load_all_textures_from_scene() -> None:
    scene = parse_scene(Path("maps/simple.cub"))

    textures = load_textures(scene)

    assert set(textures) == {"NO", "SO", "WE", "EA"}
    assert all(len(columns) == TEXTURE_SIZE for columns in textures.values())
    assert textures["NO"][0].get_width() == 1
