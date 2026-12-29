import subprocess
import sys
from pathlib import Path

import pytest

from forganizer.cli import main


def test_main_organizes_a_directory_with_spaces_after_approval(tmp_path, monkeypatch, capsys):
    source = tmp_path / "incoming files"
    source.mkdir()
    document = source / "report.pdf"
    document.write_text("report", encoding="utf-8")
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setattr("builtins.input", lambda prompt: "y")

    assert main([str(source)]) == 0
    assert "Moved 1 of 1 files." in capsys.readouterr().out
    assert (tmp_path / "Documents" / document.name).read_text(encoding="utf-8") == "report"
    assert not document.exists()


def test_main_reports_a_missing_directory(tmp_path, capsys):
    missing = tmp_path / "missing"

    assert main([str(missing)]) == 1
    error = capsys.readouterr().err
    assert error.startswith("Error:")
    assert str(missing) in error


def test_main_leaves_files_in_place_when_user_declines(tmp_path, monkeypatch, capsys):
    source = tmp_path / "incoming"
    source.mkdir()
    document = source / "report.pdf"
    document.touch()
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setattr("builtins.input", lambda prompt: "")

    assert main([str(source)]) == 0
    assert "Moved " not in capsys.readouterr().out
    assert document.is_file()
    assert not (tmp_path / "Documents").exists()


def test_main_returns_failure_when_a_move_is_skipped(tmp_path, monkeypatch, capsys):
    source = tmp_path / "incoming"
    source.mkdir()
    (source / "duplicate.jpg").touch()
    pictures = tmp_path / "Pictures"
    pictures.mkdir()
    (pictures / "duplicate.jpg").touch()
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setattr("builtins.input", lambda prompt: "y")

    assert main([str(source)]) == 1
    output = capsys.readouterr().out
    assert "skipped: duplicate.jpg (Possible duplicate)" in output
    assert "Moved 0 of 1 files." in output
    assert (source / "duplicate.jpg").is_file()


def test_main_requires_a_directory_argument(capsys):
    with pytest.raises(SystemExit) as exit_info:
        main([])

    assert exit_info.value.code == 2
    assert "directory" in capsys.readouterr().err


def test_module_entry_point_offers_help():
    result = subprocess.run(
        [sys.executable, "-B", "-m", "forganizer", "--help"],
        capture_output=True,
        text=True,
        check=True,
    )

    assert "usage: forganizer" in result.stdout
    assert "directory" in result.stdout
