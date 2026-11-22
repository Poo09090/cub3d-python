import os
import subprocess
import sys
from pathlib import Path

import pygame


def test_render_png_writes_frame(tmp_path: Path) -> None:
    output = tmp_path / "frame.png"
    env = {**os.environ, "SDL_VIDEODRIVER": "dummy"}

    result = subprocess.run(
        [sys.executable, "tools/render_png.py", "maps/simple.cub", str(output)],
        capture_output=True,
        text=True,
        env=env,
        timeout=120,
    )

    assert result.returncode == 0, result.stderr
    assert "на кадр" in result.stdout
    surface = pygame.image.load(str(output))
    assert surface.get_size() == (960, 600)
    colors = {surface.get_at((x, y))[:3] for x in range(0, 960, 13) for y in range(0, 600, 17)}
    assert len(colors) > 5


def test_render_png_usage(tmp_path: Path) -> None:
    env = {**os.environ, "SDL_VIDEODRIVER": "dummy"}

    result = subprocess.run(
        [sys.executable, "tools/render_png.py", "maps/simple.cub"],
        capture_output=True,
        text=True,
        env=env,
        timeout=120,
    )

    assert result.returncode == 2
    assert "Usage" in result.stdout
