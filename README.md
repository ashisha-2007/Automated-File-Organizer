# ⚡ Automated File Organizer

A desktop app built with Python and Tkinter that sorts a messy folder into labelled sub-folders in one click.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-purple)
![License](https://img.shields.io/badge/License-MIT-green)

---

## Features

- Sorts files into **Images, Documents, Videos, Audio, Archives, Others**
- Handles **duplicate filenames** automatically (appends `_1`, `_2`, …)
- Shows a **live progress bar** and per-file status while running
- Generates a **timestamped log file** in the target folder
- Opens a **filterable / sortable Report window** after each run
- Inline **result toast banner** — green on success, cyan when already arranged
- Double-click any row in the report to open the file in Explorer / Finder

---

## Project Structure

```
file-organizer/
├── main.py              ← entry point  (run this)
├── requirements.txt
├── README.md
└── src/
    ├── organizer.py     ← core logic (no UI)
    ├── app.py           ← main window (FileOrganizerApp)
    └── report_window.py ← report popup (ReportWindow)
```

---

## Getting Started

### Prerequisites
- Python 3.8 or newer
- Tkinter (bundled with the standard Python installer on Windows and macOS)

On Linux you may need to install it separately:
```bash
sudo apt install python3-tk
```

### Installation

```bash
git clone https://github.com/your-username/file-organizer.git
cd file-organizer
```

No third-party packages are required — the project uses only the Python standard library.

### Run

```bash
python main.py
```

---

## How It Works

1. Click **Browse** and pick any folder.
2. Click **✦ ORGANIZE FILES ✦**.
3. Files are moved into sub-folders:

| Category  | Extensions |
|-----------|-----------|
| Images    | `.jpg` `.jpeg` `.png` `.gif` `.bmp` `.svg` `.webp` |
| Documents | `.pdf` `.docx` `.doc` `.txt` `.pptx` `.xlsx` `.csv` … |
| Videos    | `.mp4` `.mkv` `.avi` `.mov` `.wmv` `.flv` `.webm` |
| Audio     | `.mp3` `.wav` `.aac` `.flac` `.ogg` `.m4a` |
| Archives  | `.zip` `.rar` `.tar` `.gz` `.7z` `.bz2` |
| Others    | everything else |

4. A log file (`organizer_log_YYYYMMDD_HHMMSS.txt`) is saved in the folder.
5. The **Report window** opens automatically — filter by category or status, sort columns, double-click to reveal a file.

---

## License

MIT — see [LICENSE](LICENSE) for details.
