import argparse
from pathlib import Path


def rename_files(folder: Path, prefix: str, dry_run: bool = False) -> None:
    if not folder.exists() or not folder.is_dir():
        raise FileNotFoundError(f"Folder not found: {folder}")

    files = sorted(item for item in folder.iterdir() if item.is_file())
    count = 0

    for index, file_path in enumerate(files, start=1):
        new_name = f"{prefix}_{index:02d}{file_path.suffix.lower()}"
        target_path = folder / new_name

        if target_path.exists():
            print(f"[SKIP] {file_path.name} -> {new_name} (already exists)")
            continue

        if dry_run:
            print(f"[DRY-RUN] {file_path.name} -> {new_name}")
        else:
            file_path.rename(target_path)
            print(f"[RENAMED] {file_path.name} -> {new_name}")
        count += 1

    print(f"Done. Processed {count} file(s).")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Rename files in a folder with a prefix and number."
    )
    parser.add_argument("folder", type=Path, help="Target folder path")
    parser.add_argument("--prefix", required=True, help="Prefix for renamed files")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview renames without modifying files",
    )
    args = parser.parse_args()
    rename_files(args.folder, prefix=args.prefix, dry_run=args.dry_run)


if __name__ == "__main__":
    main()