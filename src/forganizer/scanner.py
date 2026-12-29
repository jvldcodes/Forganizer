import sys
from os import PathLike, scandir
from os.path import expanduser, isdir
from pathlib import Path


def validate_directory(path: str | PathLike[str]) -> bool:
    """Check that path points to a directory and report failures to stderr."""
    if isdir(expanduser(path)):
        return True

    print("Error: Directory was not found.", file=sys.stderr)
    return False


def scan_directory(directory: str | PathLike[str]) -> list[Path]:
    """Return paths to regular files directly inside directory."""
    files: list[Path] = []
    with scandir(expanduser(directory)) as entries:
        for entry in entries:
            if entry.is_file(follow_symlinks=False):
                files.append(Path(entry.path))

    return files
