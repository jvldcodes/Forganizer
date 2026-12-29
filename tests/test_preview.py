from pathlib import Path

import pytest

from forganizer.preview import preview_changes


def test_preview_counts_groups_by_destination_and_returns_approved_paths(
    tmp_path, monkeypatch, capsys
):
    home = tmp_path.resolve()
    source = home / "Documents"
    source.mkdir()
    filenames = ("report.pdf", "photo.jpg", "task.py")
    for name in filenames:
        (source / name).touch()
    (source / "nested").mkdir()
    (source / "nested" / "clip.mov").touch()

    destination = home / "Pictures"
    answers = iter([str(destination), "yes"])
    monkeypatch.setattr(Path, "home", lambda: home)
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))

    plan = preview_changes(source)

    assert set(plan) == {
        (source / "photo.jpg", destination / "photo.jpg"),
        (source / "task.py", destination / "task.py"),
    }
    assert capsys.readouterr().out.splitlines() == [
        f"{source}: 3 files -> moved: 2 files",
        f"{source} -> {destination}: 2 files",
    ]
    assert all((source / name).is_file() for name in filenames)
    assert not destination.exists()


@pytest.mark.parametrize("answer", ["", "no", "maybe"])
def test_preview_returns_no_plan_when_user_does_not_approve(tmp_path, monkeypatch, answer):
    source = tmp_path / "incoming"
    source.mkdir()
    (source / "photo.jpg").touch()
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setattr("builtins.input", lambda prompt: answer)

    assert preview_changes(source) == ()
    assert not (tmp_path / "Pictures").exists()


def test_empty_directory_needs_no_confirmation(tmp_path, monkeypatch, capsys):
    def unexpected_prompt(prompt):
        raise AssertionError(prompt)

    monkeypatch.setattr("builtins.input", unexpected_prompt)
    assert preview_changes(tmp_path) == ()
    assert capsys.readouterr().out == f"{tmp_path}: 0 files -> moved: 0 files\n"
