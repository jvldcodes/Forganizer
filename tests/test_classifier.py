from pathlib import Path

from forganizer.classifier import classify_files


def test_classifies_default_extensions_and_extensionless_files(monkeypatch):
    expected = {
        "documents": [Path("report.PDF"), Path("notes.txt"), Path("page.docx"), Path("readme.md")],
        "images": [Path("photo.JPG"), Path("cover.png")],
        "videos": [Path("clip.mp4"), Path("movie.MOV")],
        "scripts": [Path("task.py")],
        "other": [Path("LICENSE")],
    }
    files = [file for group in expected.values() for file in group]

    def unexpected_prompt(prompt):
        raise AssertionError(prompt)

    monkeypatch.setattr("builtins.input", unexpected_prompt)
    assert classify_files(files) == expected
    assert classify_files([]) == {}


def test_prompts_once_per_unknown_extension_and_accepts_blank(monkeypatch):
    files = [Path("first.csv"), Path("second.CSV"), Path("archive.zip")]
    answers = iter([" Spreadsheets ", ""])
    prompts = []

    def respond(prompt):
        prompts.append(prompt)
        return next(answers)

    monkeypatch.setattr("builtins.input", respond)

    assert classify_files(files) == {"spreadsheets": files[:2], "other": files[2:]}
    assert prompts == [
        "Category for .csv (Enter for other): ",
        "Category for .zip (Enter for other): ",
    ]
