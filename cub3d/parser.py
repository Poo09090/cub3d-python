import re
from collections.abc import Sequence
from pathlib import Path
from typing import Final

from .exceptions import SceneFormatError
from .scene import MAP_CHARS_RE, Color

ELEMENT_IDS: Final = ("NO", "SO", "WE", "EA", "F", "C")
COLOR_IDS: Final = ("F", "C")
COLOR_RE: Final = re.compile(r"^\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*$")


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
