from pathlib import Path


def classify_files(files: list[Path]) -> dict[str, list[Path]]:
    """Group files by suffix, prompting once per unfamiliar extension."""
    categories_by_suffix = {
        "": "other",
        ".pdf": "documents",
        ".txt": "documents",
        ".docx": "documents",
        ".md": "documents",
        ".png": "images",
        ".jpg": "images",
        ".mp4": "videos",
        ".mov": "videos",
        ".py": "scripts",
    }
    grouped_files: dict[str, list[Path]] = {}
    for file in files:
        suffix = file.suffix.lower()
        if suffix not in categories_by_suffix:
            category = input(f"Category for {suffix} (Enter for other): ")
            categories_by_suffix[suffix] = category.strip().lower() or "other"

        category = categories_by_suffix[suffix]
        grouped_files.setdefault(category, []).append(file)

    return grouped_files
