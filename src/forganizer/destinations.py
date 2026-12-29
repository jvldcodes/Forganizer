import sys
from pathlib import Path


def destination_for(category: str, *, create: bool = True) -> Path:
    """Return a category's destination, optionally creating it on blank input."""
    category = category.strip()
    home = Path.home()
    default_folders = {
        "documents": "Documents",
        "images": "Pictures",
        "videos": "Movies" if sys.platform == "darwin" else "Videos",
    }
    default_folder = default_folders.get(category.lower())
    if default_folder is not None:
        return home / default_folder

    chosen_path = input(f"Destination for {category!r} (Enter to use ~/{category}): ").strip()
    if chosen_path:
        return Path(chosen_path).expanduser().absolute()

    if not category or category == ".." or Path(category).name != category:
        raise ValueError("The category must be a single folder name.")

    destination = home / category
    if create:
        destination.mkdir(exist_ok=True)
    return destination
