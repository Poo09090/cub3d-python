from pathlib import Path

import pygame
import pytest

from cub3d.game import Game
from cub3d.parser import parse_scene
from cub3d.renderer import HEIGHT, WIDTH


class Keys(dict[int, bool]):
    def __missing__(self, key: int) -> bool:
        return False


def make_game() -> Game:
    return Game(parse_scene(Path("maps/simple.cub")), width=64, height=40)


def test_window_size() -> None:
    game = make_game()

    assert game.screen.get_size() == (64, 40)
    assert (WIDTH, HEIGHT) == (960, 600)


def test_quit_event_stops_loop() -> None:
    game = make_game()

    pygame.event.post(pygame.event.Event(pygame.QUIT))
    game.handle_events()

    assert not game.running


def test_escape_stops_loop() -> None:
    game = make_game()

    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
    game.handle_events()

    assert not game.running


def test_update_moves_forward(monkeypatch: pytest.MonkeyPatch) -> None:
    game = make_game()
    pressed = Keys({pygame.K_w: True})
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: pressed)
    start_y = game.player.y

    game.update(0.1)

    assert game.player.y == pytest.approx(start_y - 0.3)
    assert game.player.x == pytest.approx(4.5)


def test_run_returns_after_quit() -> None:
    game = make_game()

    pygame.event.post(pygame.event.Event(pygame.QUIT))
    game.run()

    assert not game.running
