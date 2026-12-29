# Forganizer

Forganizer is a command-line tool for sorting the files in a folder by extension. Point it at a folder such as Downloads and it shows how many files would move to each destination. You approve the preview before it moves anything. It scans only the regular files directly inside the folder you give it and skips symbolic links.

## Install

You need Python 3.10 or later. On Linux or macOS, run:

```bash
git clone https://github.com/jvldcodes/Forganizer.git
cd Forganizer
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
```

On Windows PowerShell, run these commands from the cloned repository:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install .
```

## Usage

With the virtual environment activated, pass the folder you want to organize:

```bash
forganizer "$HOME/Downloads"
```

On Windows PowerShell, you can run the command directly from the virtual environment:

```powershell
.\.venv\Scripts\forganizer.exe "$HOME\Downloads"
```

By default, documents go to `Documents`, images to `Pictures`, and videos to `Videos` (`Movies` on macOS) under your home folder. Forganizer asks you to categorize unfamiliar extensions and to choose a destination for categories without a default folder, such as scripts. Press Enter at the destination prompt to use a folder named after that category in your home folder.

Review the preview, then type `y` to proceed or press Enter to cancel. Forganizer reports and skips existing destination filenames, permission failures, and moves between drives.

Use `forganizer --help` to see the command options. The CLI has been tested end to end on Linux.
