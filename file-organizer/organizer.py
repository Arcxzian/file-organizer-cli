import argparse
import shutil
from pathlib import Path

EXTENSION_MAP = {
    "Images": {".png", ".jpg", ".jpeg", ".gif", ".webp"},
    "Documents": {".pdf", ".docx", ".xlsx", ".pptx", ".txt", ".md"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "Code": {".py", ".js", ".ts", ".html", ".css", ".json"},
}


def get_category(extension: str) -> str:
    ext = extension.lower()
    for category, extensions in EXTENSION_MAP.items():
        if ext in extensions:
            return category
    return "Other"


def organize_folder(target_dir: Path, dry_run: bool = False) -> None:
    if not target_dir.exists() or not target_dir.is_dir():
        raise FileNotFoundError(f"Folder not found: {target_dir}")

    moved_count = 0
    for item in target_dir.iterdir():
        if item.is_dir() or item.name == "organizer.py":
            continue

        category = get_category(item.suffix)
        dest_folder = target_dir / category
        dest_path = dest_folder / item.name

        if dry_run:
            print(f"[DRY-RUN] {item.name} -> {category}/")
        else:
            dest_folder.mkdir(exist_ok=True)
            shutil.move(str(item), str(dest_path))
            print(f"[MOVED] {item.name} -> {category}/")
        moved_count += 1

    print(f"Done. Processed {moved_count} file(s).")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Organize files in a directory into category subfolders."
    )
    parser.add_argument(
        "folder",
        type=Path,
        help="Path to the target folder to organize",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview planned moves without modifying files",
    )
    args = parser.parse_args()
    organize_folder(args.folder, dry_run=args.dry_run)


if __name__ == "__main__":
    main()