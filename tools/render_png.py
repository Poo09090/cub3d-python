import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pygame

from cub3d.parser import parse_scene
from cub3d.player import Player
from cub3d.renderer import HEIGHT, WIDTH, draw_frame
from cub3d.textures import load_textures

FRAMES = 50


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: python tools/render_png.py <файл.cub> <кадр.png>")
        return 2
    scene = parse_scene(Path(argv[0]))
    output = Path(argv[1])
    pygame.init()
    pygame.display.set_mode((1, 1))
    surface = pygame.Surface((WIDTH, HEIGHT))
    textures = load_textures(scene)
    player = Player.from_spawn(scene.spawn)
    draw_frame(surface, scene, player, textures)
    pygame.image.save(surface, str(output))
    start = time.perf_counter()
    for _ in range(FRAMES):
        draw_frame(surface, scene, player, textures)
    elapsed = (time.perf_counter() - start) / FRAMES
    print(f"{output}: {WIDTH}x{HEIGHT}, {elapsed * 1000:.1f} ms на кадр")
    pygame.quit()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
