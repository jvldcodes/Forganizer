from pathlib import Path

import pytest

from forganizer.scanner import scan_directory, validate_directory


def test_validate_directory_accepts_existing_path(tmp_path, capsys):
    assert validate_directory(str(tmp_path)) is True
    assert capsys.readouterr().err == ""


def test_validate_directory_reports_missing_path(tmp_path, capsys):
    assert validate_directory(tmp_path / "missing") is False
    assert capsys.readouterr().err == "Error: Directory was not found.\n"


def test_scan_directory_returns_files_and_skips_subdirectories(tmp_path):
    report = tmp_path / "report.pdf"
    hidden = tmp_path / ".hidden"
    report.touch()
    hidden.touch()
    subdirectory = tmp_path / "nested"
    subdirectory.mkdir()
    (subdirectory / "photo.jpg").touch()

    files = scan_directory(tmp_path)

    assert isinstance(files, list)
    assert all(isinstance(file, Path) for file in files)
    assert sorted(files) == sorted([report, hidden])


def test_scan_directory_returns_empty_list_for_empty_directory(tmp_path):
    assert scan_directory(tmp_path) == []


def test_scan_directory_raises_for_missing_directory(tmp_path):
    with pytest.raises(FileNotFoundError):
        scan_directory(tmp_path / "missing")
