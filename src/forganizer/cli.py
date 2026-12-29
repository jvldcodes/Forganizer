import argparse
import sys
from collections.abc import Sequence

from .move import move_files
from .preview import preview_changes


def main(argv: Sequence[str] | None = None) -> int:
    """Preview and, with approval, organize files in a directory."""
    parser = argparse.ArgumentParser(
        prog="forganizer", description="Preview and organize files by extension."
    )
    parser.add_argument("directory", help="directory containing the files to organize")
    args = parser.parse_args(argv)

    try:
        plan = preview_changes(args.directory)
    except (OSError, RuntimeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except EOFError:
        print("Error: Input ended before moves were approved.", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nCancelled.", file=sys.stderr)
        return 130

    if not plan:
        return 0

    moved_count = move_files(plan)
    print(f"Moved {moved_count} of {len(plan)} files.")
    return 0 if moved_count == len(plan) else 1
