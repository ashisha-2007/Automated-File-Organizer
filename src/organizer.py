"""
organizer.py
------------
Core logic for the Automated File Organizer.
No UI dependencies — can be used standalone or imported by the GUI.
"""

import os
import shutil
import logging
from datetime import datetime


# ─────────────────────────────────────────────
#  FILE CATEGORY DEFINITIONS
# ─────────────────────────────────────────────
FILE_CATEGORIES = {
    "Images":    (".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp"),
    "Documents": (".pdf", ".docx", ".doc", ".txt", ".pptx", ".ppt",
                  ".xlsx", ".xls", ".odt", ".csv"),
    "Videos":    (".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm"),
    "Audio":     (".mp3", ".wav", ".aac", ".flac", ".ogg", ".m4a"),
    "Archives":  (".zip", ".rar", ".tar", ".gz", ".7z", ".bz2"),
    "Others":    ()
}

CATEGORY_ICONS = {
    "Images":    "🖼️",
    "Documents": "📄",
    "Videos":    "🎬",
    "Audio":     "🎵",
    "Archives":  "🗜️",
    "Others":    "📦",
}


def get_category(extension: str) -> str:
    """Return the category name for a given file extension."""
    for category, extensions in FILE_CATEGORIES.items():
        if extension in extensions:
            return category
    return "Others"


def make_unique_path(destination: str) -> str:
    """Append a counter suffix if the destination path already exists."""
    if not os.path.exists(destination):
        return destination
    base, ext = os.path.splitext(destination)
    counter = 1
    while os.path.exists(f"{base}_{counter}{ext}"):
        counter += 1
    return f"{base}_{counter}{ext}"


def setup_logger(log_path: str) -> logging.Logger:
    """Create a logger that writes to both a file and stdout."""
    logger = logging.getLogger("FileOrganizer")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    formatter = logging.Formatter(
        "%(asctime)s  [%(levelname)s]  %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    fh = logging.FileHandler(log_path, encoding="utf-8")
    fh.setLevel(logging.INFO)
    fh.setFormatter(formatter)

    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    ch.setFormatter(formatter)

    logger.addHandler(fh)
    logger.addHandler(ch)
    return logger


def organize_folder(folder_path: str,
                    progress_callback=None,
                    status_callback=None) -> dict:
    """
    Move every loose file in folder_path into a matching category sub-folder.

    Parameters
    ----------
    folder_path       : Absolute path to the folder to organise.
    progress_callback : Optional callable(current: int, total: int).
    status_callback   : Optional callable(message: str).

    Returns
    -------
    dict with keys: moved, skipped, errors, log_path, records, already_arranged
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_path  = os.path.join(folder_path, f"organizer_log_{timestamp}.txt")
    logger    = setup_logger(log_path)

    logger.info("=" * 60)
    logger.info("File Organizer Session Started")
    logger.info(f"Target folder : {folder_path}")
    logger.info("=" * 60)

    files = [
        f for f in os.listdir(folder_path)
        if os.path.isfile(os.path.join(folder_path, f))
        and not f.startswith("organizer_log_")
    ]

    total   = len(files)
    moved   = skipped = errors = 0
    records = []

    if total == 0:
        logger.info("No files found to organise.")
        return {
            "moved": 0, "skipped": 0, "errors": 0,
            "log_path": log_path, "records": [],
            "already_arranged": True
        }

    for index, filename in enumerate(files, start=1):
        if progress_callback:
            progress_callback(index, total)
        if status_callback:
            status_callback(f"Processing: {filename}")

        source_path     = os.path.join(folder_path, filename)
        _, ext          = os.path.splitext(filename)
        category        = get_category(ext.lower())
        category_folder = os.path.join(folder_path, category)
        os.makedirs(category_folder, exist_ok=True)

        destination   = make_unique_path(os.path.join(category_folder, filename))
        dest_filename = os.path.basename(destination)
        dest_name     = f"{category}/{dest_filename}"

        try:
            shutil.move(source_path, destination)
            moved += 1
            status = "Moved"
            logger.info(f"MOVED  | {filename:40s} → {dest_name}")
        except PermissionError:
            skipped += 1
            status = "Skipped"
            dest_name = destination = "—"
            logger.warning(f"SKIP   | {filename} — permission denied")
        except Exception as exc:
            errors += 1
            status = "Error"
            dest_name = str(exc)
            destination = ""
            logger.error(f"ERROR  | {filename} — {exc}")

        records.append({
            "filename":      filename,
            "category":      category,
            "dest_name":     dest_name,
            "dest_filename": dest_filename,
            "destination":   destination,
            "status":        status,
            "ext":           ext.lower() if ext else "(none)",
        })

    logger.info("-" * 60)
    logger.info(
        f"Session complete — Moved: {moved} | Skipped: {skipped} | Errors: {errors}"
    )
    logger.info("=" * 60)

    return {
        "moved":            moved,
        "skipped":          skipped,
        "errors":           errors,
        "log_path":         log_path,
        "records":          records,
        "already_arranged": False,
    }
