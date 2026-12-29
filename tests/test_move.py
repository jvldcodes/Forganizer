import errno
from pathlib import Path

import pytest

from forganizer import move
from forganizer.preview import preview_changes


def test_approved_plan_moves_files_and_preserves_existing_destination(
    tmp_path, monkeypatch, capsys
):
    source = tmp_path / "incoming"
    source.mkdir()
    pictures = tmp_path / "Pictures"
    pictures.mkdir()
    duplicate = pictures / "duplicate.jpg"
    duplicate.write_text("existing photo", encoding="utf-8")
    (source / duplicate.name).write_text("incoming photo", encoding="utf-8")
    (source / "new.jpg").write_text("new photo", encoding="utf-8")

    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setattr("builtins.input", lambda prompt: "yes")
    plan = preview_changes(source)
    capsys.readouterr()

    assert move.move_files(plan) == 1
    assert capsys.readouterr().out == "skipped: duplicate.jpg (Possible duplicate)\n"
    assert duplicate.read_text(encoding="utf-8") == "existing photo"
    assert (source / duplicate.name).read_text(encoding="utf-8") == "incoming photo"
    assert (pictures / "new.jpg").read_text(encoding="utf-8") == "new photo"
    assert not (source / "new.jpg").exists()


@pytest.mark.parametrize(
    ("error_number", "message"),
    [
        (errno.EXDEV, "Moving between drives is not supported"),
        (errno.EACCES, "Permission denied"),
    ],
)
def test_move_reports_failure_and_continues(
    tmp_path, monkeypatch, capsys, error_number, message
):
    blocked = tmp_path / "blocked.txt"
    allowed = tmp_path / "allowed.txt"
    blocked.touch()
    allowed.touch()
    destination = tmp_path / "destination"
    rename = move._rename_without_replacing

    def fail_first(source, target):
        if source == blocked:
            raise OSError(error_number, "Permission denied")
        rename(source, target)

    monkeypatch.setattr(move, "_rename_without_replacing", fail_first)

    assert move.move_files((
        (blocked, destination / blocked.name),
        (allowed, destination / allowed.name),
    )) == 1
    assert f"({message})" in capsys.readouterr().out
    assert blocked.is_file()
    assert not (destination / blocked.name).exists()
    assert not allowed.exists()
    assert (destination / allowed.name).is_file()


def test_declined_preview_yields_no_moves(tmp_path, monkeypatch):
    source = tmp_path / "incoming"
    source.mkdir()
    document = source / "report.pdf"
    document.touch()
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setattr("builtins.input", lambda prompt: "")

    assert move.move_files(preview_changes(source)) == 0
    assert document.is_file()
    assert not (tmp_path / "Documents").exists()



@pytest.fixture
def relative_symlink(tmp_path):
    source = tmp_path.resolve() / "incoming"
    source.mkdir()
    target = source.parent / "target.pdf"
    target.write_text("linked content", encoding="utf-8")
    link = source / "shortcut.pdf"
    try:
        link.symlink_to(Path("..") / target.name)
    except OSError as error:
        if getattr(error, "winerror", None) == 1314:
            pytest.skip("Creating symbolic links requires extra permissions on Windows")
        raise
    return link


def test_preview_and_move_leave_relative_symlink_in_place(
    relative_symlink, monkeypatch, capsys
):
    source = relative_symlink.parent
    home = source.parent
    document = source / "report.pdf"
    document.touch()
    destination = home / "Documents"
    monkeypatch.setattr(Path, "home", lambda: home)
    monkeypatch.setattr("builtins.input", lambda prompt: "yes")

    plan = preview_changes(source)

    assert plan == ((document, destination / document.name),)
    assert capsys.readouterr().out.splitlines()[0] == f"{source}: 1 files -> moved: 1 files"
    assert move.move_files(plan) == 1
    assert relative_symlink.is_symlink()
    assert relative_symlink.read_text(encoding="utf-8") == "linked content"
    assert not (destination / relative_symlink.name).is_symlink()


def test_move_skips_file_replaced_by_symlink_after_preview(
    relative_symlink, monkeypatch, capsys
):
    source = relative_symlink.parent
    home = source.parent
    document = source / "report.pdf"
    document.touch()
    monkeypatch.setattr(Path, "home", lambda: home)
    monkeypatch.setattr("builtins.input", lambda prompt: "yes")
    plan = preview_changes(source)
    capsys.readouterr()

    document.unlink()
    relative_symlink.rename(document)

    assert move.move_files(plan) == 0
    assert capsys.readouterr().out == "skipped: report.pdf (Symbolic link)\n"
    assert document.is_symlink()
    assert document.read_text(encoding="utf-8") == "linked content"
    assert not (home / "Documents").exists()
