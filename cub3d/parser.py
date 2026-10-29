import re
from collections.abc import Sequence
from pathlib import Path
from typing import Final

from .exceptions import SceneFormatError
from .scene import (
    FLOOR,
    MAP_CHARS,
    MAP_CHARS_RE,
    PLAYER_CHARS,
    PLAYER_DIRECTIONS,
    VOID,
    Color,
    Direction,
    Scene,
    Spawn,
)

ELEMENT_IDS: Final = ("NO", "SO", "WE", "EA", "F", "C")
TEXTURE_IDS: Final[tuple[Direction, ...]] = ("NO", "SO", "WE", "EA")
COLOR_RE: Final = re.compile(r"^\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*$")


def parse_scene(path: str | Path) -> Scene:
    scene_path = Path(path)
    lines = scene_path.read_text(encoding="utf-8").splitlines()
    values, map_start = _read_elements(lines)
    cells, spawn = _read_map_lines(lines, map_start)
    textures: dict[Direction, Path] = {
        direction: _texture(scene_path, values, direction) for direction in TEXTURE_IDS
    }
    floor = _parse_color("F", *values["F"])
    ceiling = _parse_color("C", *values["C"])
    return Scene(
        width=len(cells[0]),
        height=len(cells),
        cells=cells,
        textures=textures,
        floor=floor,
        ceiling=ceiling,
        spawn=spawn,
    )


def _read_elements(lines: Sequence[str]) -> tuple[dict[str, tuple[str, int]], int]:
    values: dict[str, tuple[str, int]] = {}
    index = 0
    while len(values) < len(ELEMENT_IDS) and index < len(lines):
        raw = lines[index]
        stripped = raw.strip()
        if not stripped:
            index += 1
            continue
        ident = stripped.split(maxsplit=1)[0]
        if ident not in ELEMENT_IDS:
            missing = [item for item in ELEMENT_IDS if item not in values]
            if missing and MAP_CHARS_RE.match(stripped):
                raise SceneFormatError(
                    f"строка {index + 1}: карта начинается раньше, чем задан элемент {missing[0]}"
                )
            raise SceneFormatError(
                f"строка {index + 1}: неизвестный элемент {ident}, "
                f"ожидается {', '.join(ELEMENT_IDS)}"
            )
        if ident in values:
            raise SceneFormatError(f"строка {index + 1}: элемент {ident} задан дважды")
        value = stripped[len(ident) :].strip()
        if not value:
            raise SceneFormatError(f"строка {index + 1}: у элемента {ident} нет значения")
        values[ident] = (value, index + 1)
        index += 1

    missing = [item for item in ELEMENT_IDS if item not in values]
    if missing:
        raise SceneFormatError(f"в файле нет элемента {missing[0]}")
    return values, index


def _read_map_lines(
    lines: Sequence[str], start: int
) -> tuple[tuple[tuple[str, ...], ...], Spawn]:
    rows = _collect_map_rows(lines, start)
    width = max(len(row) for row in rows)
    padded = [row.ljust(width) for row in rows]
    spawn, cells = _find_spawn(padded)
    _check_closed(cells)
    return tuple(tuple(row) for row in cells), spawn


def _collect_map_rows(lines: Sequence[str], start: int) -> list[str]:
    index = start
    while index < len(lines) and not lines[index].strip():
        index += 1
    rows: list[str] = []
    while index < len(lines):
        raw = lines[index]
        if not raw.strip():
            if any(line.strip() for line in lines[index:]):
                raise SceneFormatError(f"строка {index + 1}: пустая строка внутри карты")
            break
        for column, char in enumerate(raw, 1):
            if char not in MAP_CHARS:
                raise SceneFormatError(
                    f"строка {index + 1}, колонка {column}: недопустимый символ {char!r} в карте"
                )
        rows.append(raw)
        index += 1
    if not rows:
        raise SceneFormatError("в файле нет карты")
    return rows


def _find_spawn(padded: Sequence[str]) -> tuple[Spawn, list[list[str]]]:
    players = [
        (column, line, char)
        for line, row in enumerate(padded)
        for column, char in enumerate(row)
        if char in PLAYER_CHARS
    ]
    if not players:
        raise SceneFormatError("в карте нет игрока: нужен один из символов N, S, E, W")
    if len(players) > 1:
        column, line, _ = players[1]
        raise SceneFormatError(f"строка {line + 1}, колонка {column + 1}: в карте второй игрок")
    column, line, char = players[0]
    cells = [[FLOOR if cell in PLAYER_CHARS else cell for cell in row] for row in padded]
    spawn = Spawn(column + 0.5, line + 0.5, PLAYER_DIRECTIONS[char])
    return spawn, cells


def _check_closed(cells: Sequence[Sequence[str]]) -> None:
    height = len(cells)
    width = len(cells[0])
    for line, row in enumerate(cells):
        for column, char in enumerate(row):
            if char != FLOOR:
                continue
            if column in (0, width - 1) or line in (0, height - 1):
                raise SceneFormatError(
                    f"карта не замкнута: клетка в строке {line + 1}, "
                    f"колонке {column + 1} стоит на краю карты"
                )
            for delta_y in (-1, 0, 1):
                for delta_x in (-1, 0, 1):
                    if delta_x == 0 and delta_y == 0:
                        continue
                    if cells[line + delta_y][column + delta_x] == VOID:
                        raise SceneFormatError(
                            f"карта не замкнута: клетка в строке {line + 1}, "
                            f"колонке {column + 1} граничит с пустотой"
                        )


def _texture(scene_path: Path, values: dict[str, tuple[str, int]], ident: str) -> Path:
    raw, line = values[ident]
    return _resolve_texture(scene_path, raw, line)


def _parse_color(ident: str, raw: str, line: int) -> Color:
    match = COLOR_RE.match(raw)
    if match is None:
        raise SceneFormatError(
            f"строка {line}: цвет {ident} должен быть тремя числами через запятую, получено {raw}"
        )
    red, green, blue = (int(group) for group in match.groups())
    if max(red, green, blue) > 255:
        raise SceneFormatError(f"строка {line}: цвет {ident} выходит за пределы 0..255: {raw}")
    return Color(red, green, blue)


def _resolve_texture(scene_path: Path, raw: str, line: int) -> Path:
    candidate = Path(raw)
    if candidate.is_absolute():
        resolved = candidate
    elif candidate.is_file():
        resolved = candidate
    else:
        resolved = scene_path.parent / candidate
    if not resolved.is_file():
        raise SceneFormatError(f"строка {line}: текстура {raw} не найдена")
    return resolved

