
import os
import shutil
import csv
from pathlib import Path
from datetime import datetime

# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
LOG_FILE = BASE_DIR / "organizer_log.csv"

EXTENSION_MAP = {
    # Documents
    ".pdf": "Documents",
    ".doc": "Documents",
    ".docx": "Documents",
    ".txt": "Documents",
    ".rtf": "Documents",
    ".odt": "Documents",
    ".xls": "Documents",
    ".xlsx": "Documents",
    ".csv": "Documents",
    ".ppt": "Documents",
    ".pptx": "Documents",

    # Images
    ".jpg": "Images",
    ".jpeg": "Images",
    ".png": "Images",
    ".gif": "Images",
    ".bmp": "Images",
    ".svg": "Images",
    ".webp": "Images",

    # Videos
    ".mp4": "Videos",
    ".mkv": "Videos",
    ".avi": "Videos",
    ".mov": "Videos",
    ".wmv": "Videos",
    ".webm": "Videos",

    # Audio
    ".mp3": "Audio",
    ".wav": "Audio",
    ".aac": "Audio",
    ".flac": "Audio",
    ".ogg": "Audio",

    # Archives
    ".zip": "Archives",
    ".rar": "Archives",
    ".7z": "Archives",
    ".tar": "Archives",
    ".gz": "Archives",

    # Code
    ".py": "Code",
    ".java": "Code",
    ".cpp": "Code",
    ".c": "Code",
    ".html": "Code",
    ".css": "Code",
    ".js": "Code",
    ".php": "Code",
    ".json": "Code",
    ".sql": "Code"
}


# ==========================================
# GET FILE CATEGORY
# ==========================================

def get_category(file_name):

    extension = Path(file_name).suffix.lower()

    return EXTENSION_MAP.get(extension, "Others")


# ==========================================
# GET ORGANIZATION PREVIEW
# ==========================================

def get_preview(folder_path):

    source = Path(folder_path).expanduser().resolve()

    if not source.exists():
        raise FileNotFoundError("Selected folder does not exist.")

    if not source.is_dir():
        raise NotADirectoryError("Please select a valid folder.")

    if source == BASE_DIR:
        raise ValueError(
            "For safety, do not organize the application folder itself."
        )

    preview = []

    with os.scandir(source) as entries:

        for entry in entries:

            if entry.is_symlink() or not entry.is_file(
                follow_symlinks=False
            ):
                continue

            category = get_category(entry.name)

            preview.append({
                "File Name": entry.name,
                "Extension": Path(entry.name).suffix.lower() or "No extension",
                "Category": category,
                "Destination": str(source / category / entry.name),
                "Size (KB)": round(entry.stat().st_size / 1024, 2)
            })

    return preview


# ==========================================
# HANDLE DUPLICATE FILE NAMES
# ==========================================

def get_unique_destination(destination):

    destination = Path(destination)

    if not destination.exists():
        return destination

    original_name = destination.stem
    extension = destination.suffix
    parent = destination.parent

    counter = 1

    while True:

        new_name = f"{original_name}_{counter}{extension}"
        new_destination = parent / new_name

        if not new_destination.exists():
            return new_destination

        counter += 1


# ==========================================
# SAVE ACTIVITY LOG
# ==========================================

def save_log(records):

    fieldnames = [
        "Date and Time",
        "File Name",
        "Category",
        "Source",
        "Destination",
        "Status",
        "Message"
    ]

    file_exists = LOG_FILE.exists() and LOG_FILE.stat().st_size > 0

    with open(
        LOG_FILE,
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(file, fieldnames=fieldnames)

        if not file_exists:
            writer.writeheader()

        writer.writerows(records)


# ==========================================
# ORGANIZE FILES
# ==========================================

def organize_files(folder_path):

    source = Path(folder_path).expanduser().resolve()

    preview = get_preview(source)

    results = []

    moved = 0
    failed = 0

    for item in preview:

        file_name = item["File Name"]
        category = item["Category"]

        source_file = source / file_name
        destination_folder = source / category

        destination_file = destination_folder / file_name

        status = "Failed"
        message = ""

        try:

            # Create category folder if necessary
            destination_folder.mkdir(exist_ok=True)

            # Find a safe filename if a duplicate exists
            destination_file = get_unique_destination(
                destination_file
            )

            # Move the file
            shutil.move(
                str(source_file),
                str(destination_file)
            )

            status = "Moved"
            message = "File moved successfully."
            moved += 1

        except PermissionError:
            message = "Permission denied. Check file access."

        except FileNotFoundError:
            message = "File was not found. It may have been moved."

        except shutil.Error as error:
            message = str(error)

        except OSError as error:
            message = str(error)

        except Exception as error:
            message = str(error)

        results.append({
            "Date and Time": datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            "File Name": file_name,
            "Category": category,
            "Source": str(source_file),
            "Destination": str(destination_file),
            "Status": status,
            "Message": message
        })

        if status == "Failed":
            failed += 1

    if results:
        save_log(results)

    return {
        "total": len(results),
        "moved": moved,
        "failed": failed,
        "results": results
    }
