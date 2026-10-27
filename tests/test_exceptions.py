from cub3d.exceptions import CubError, SceneFormatError


def test_format_error_is_cub_error() -> None:
    assert issubclass(SceneFormatError, CubError)


def test_error_keeps_message() -> None:
    err = SceneFormatError("строка 10, колонка 4: недопустимый символ '2' в карте")
    assert "колонка 4" in str(err)
