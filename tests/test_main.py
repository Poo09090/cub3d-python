import pytest

import main as entry


def test_usage_without_argument(capsys: pytest.CaptureFixture[str]) -> None:
    assert entry.main([]) == 2
    assert "Usage" in capsys.readouterr().out


def test_too_many_arguments(capsys: pytest.CaptureFixture[str]) -> None:
    assert entry.main(["maps/simple.cub", "extra"]) == 2
    assert "Usage" in capsys.readouterr().out


def test_missing_file(capsys: pytest.CaptureFixture[str]) -> None:
    assert entry.main(["maps/nope.cub"]) == 1
    assert "Error:" in capsys.readouterr().out


def test_broken_map(capsys: pytest.CaptureFixture[str]) -> None:
    assert entry.main(["maps/bad/no_player.cub"]) == 1
    output = capsys.readouterr().out
    assert "Error:" in output
    assert "Traceback" not in output
