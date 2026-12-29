from pathlib import Path
from types import SimpleNamespace

import pytest

from forganizer import destinations


@pytest.mark.parametrize(
    ("platform", "video_folder"),
    [("linux", "Videos"), ("win32", "Videos"), ("darwin", "Movies")],
)
def test_default_destinations(tmp_path, monkeypatch, platform, video_folder):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setattr(destinations, "sys", SimpleNamespace(platform=platform))

    def unexpected_prompt(prompt):
        raise AssertionError(prompt)

    monkeypatch.setattr("builtins.input", unexpected_prompt)
    assert destinations.destination_for("Documents") == tmp_path / "Documents"
    assert destinations.destination_for("images") == tmp_path / "Pictures"
    assert destinations.destination_for("videos") == tmp_path / video_folder


def test_custom_destination_expands_home(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    monkeypatch.setattr("builtins.input", lambda prompt: "~/My Scripts")

    destination = destinations.destination_for("scripts")

    assert destination == tmp_path / "My Scripts"
    assert not destination.exists()


def test_blank_answer_creates_a_home_directory_only_when_requested(tmp_path, monkeypatch):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setattr("builtins.input", lambda prompt: "")

    destination = destinations.destination_for("scripts", create=False)
    assert destination == tmp_path / "scripts"
    assert not destination.exists()

    assert destinations.destination_for("scripts") == destination
    assert destination.is_dir()


def test_blank_answer_rejects_category_that_escapes_home(tmp_path, monkeypatch):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setattr("builtins.input", lambda prompt: "")

    with pytest.raises(ValueError, match="single folder name"):
        destinations.destination_for("../outside")
