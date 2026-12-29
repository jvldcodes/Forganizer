from os import PathLike
from pathlib import Path

from .classifier import classify_files
from .destinations import destination_for
from .move import MovePlan
from .scanner import scan_directory


def preview_changes(directory: str | PathLike[str]) -> MovePlan:
    """Print proposed moves and return the approved source and destination pairs."""
    files = scan_directory(directory)
    source = Path(directory).expanduser()
    source_directory = source.resolve()
    files_by_destination: dict[Path, int] = {}
    planned_moves: list[tuple[Path, Path]] = []

    for category, category_files in classify_files(files).items():
        destination = destination_for(category, create=False).resolve()
        if destination == source_directory:
            continue

        for file in category_files:
            planned_moves.append((source_directory / file.name, destination / file.name))

        files_by_destination[destination] = (
            files_by_destination.get(destination, 0) + len(category_files)
        )

    moved_count = len(planned_moves)
    print(f"{source}: {len(files)} files -> moved: {moved_count} files")
    for destination, count in sorted(files_by_destination.items()):
        print(f"{source} -> {destination}: {count} files")

    if not planned_moves:
        return ()

    answer = input("Proceed with these moves? [y/N] ")
    if answer.strip().lower() in {"y", "yes"}:
        return tuple(planned_moves)
    return ()
