from os import PathLike
from pathlib import Path

from .classifier import classify_files
from .destinations import destination_for
from .scanner import scan_directory


def preview_changes(directory: str | PathLike[str]) -> bool:
    """Print proposed moves and return whether the user approves them."""
    files = scan_directory(directory)
    source = Path(directory).expanduser()
    source_directory = source.resolve()
    files_by_destination: dict[Path, int] = {}

    for category, category_files in classify_files(files).items():
        destination = destination_for(category, create=False).resolve()
        if destination == source_directory:
            continue

        files_by_destination[destination] = (
            files_by_destination.get(destination, 0) + len(category_files)
        )

    moved_count = sum(files_by_destination.values())
    print(f"{source}: {len(files)} files -> moved: {moved_count} files")
    for destination, count in sorted(files_by_destination.items()):
        print(f"{source} -> {destination}: {count} files")

    if moved_count == 0:
        return False

    answer = input("Proceed with these moves? [y/N] ")
    return answer.strip().lower() in {"y", "yes"}
