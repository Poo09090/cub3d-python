import sys
from pathlib import Path

from cub3d.exceptions import CubError
from cub3d.game import Game, PygameError
from cub3d.parser import parse_scene

USAGE = "Usage: python main.py <файл.cub>"


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(USAGE)
        return 2
    try:
        scene = parse_scene(Path(argv[0]))
    except OSError:
        print(f"Error: не удалось прочитать файл {argv[0]}")
        return 1
    except CubError as exc:
        print(f"Error: {exc}")
        return 1
    try:
        Game(scene).run()
    except PygameError as exc:
        print(f"Error: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
