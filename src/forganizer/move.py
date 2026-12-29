import ctypes
import errno
import os
import stat
import sys
from pathlib import Path

MovePlan = tuple[tuple[Path, Path], ...]

_AT_FDCWD = -100
_RENAME_NOREPLACE = 1
_RENAME_EXCL = 4


def _rename_without_replacing(source: Path, destination: Path) -> None:
    """Rename on the same filesystem, with the OS enforcing no replacement."""
    if os.name == "nt":
        os.rename(source, destination)
        return

    library = ctypes.CDLL(None, use_errno=True)
    source_path = os.fsencode(source)
    destination_path = os.fsencode(destination)
    if b"\0" in source_path or b"\0" in destination_path:
        raise ValueError("Path contains a null byte.")

    if sys.platform == "linux" and hasattr(library, "renameat2"):
        rename = library.renameat2
        rename.argtypes = [
            ctypes.c_int,
            ctypes.c_char_p,
            ctypes.c_int,
            ctypes.c_char_p,
            ctypes.c_uint,
        ]
        rename.restype = ctypes.c_int
        result = rename(
            _AT_FDCWD, source_path, _AT_FDCWD, destination_path, _RENAME_NOREPLACE
        )
    elif sys.platform == "darwin" and hasattr(library, "renamex_np"):
        rename = library.renamex_np
        rename.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_uint]
        rename.restype = ctypes.c_int
        result = rename(source_path, destination_path, _RENAME_EXCL)
    else:
        raise OSError(errno.ENOTSUP, "This platform lacks a no-overwrite rename.")

    if result != 0:
        error_number = ctypes.get_errno()
        raise OSError(error_number, os.strerror(error_number))


def move_files(plan: MovePlan) -> int:
    """Execute an approved plan and return the number of successful moves."""
    moved_count = 0
    for source, destination in plan:
        try:
            source_mode = source.lstat().st_mode
            if stat.S_ISLNK(source_mode):
                print(f"skipped: {source.name} (Symbolic link)")
                continue
            if not stat.S_ISREG(source_mode):
                print(f"skipped: {source} (Source is no longer a regular file)")
                continue

            destination.parent.mkdir(parents=True, exist_ok=True)
            try:
                _rename_without_replacing(source, destination)
            except FileExistsError:
                print(f"skipped: {source.name} (Possible duplicate)")
                continue
        except OSError as error:
            reason = error.strerror or str(error)
            if error.errno == errno.EXDEV or getattr(error, "winerror", None) == 17:
                reason = "Moving between drives is not supported"
            print(f"skipped: {source} -> {destination} ({reason})")
        except ValueError as error:
            print(f"skipped: {source} -> {destination} ({error})")
        else:
            moved_count += 1

    return moved_count
