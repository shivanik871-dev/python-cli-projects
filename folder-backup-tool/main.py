import argparse
import os
import shutil
import hashlib
import logging
import zipfile
from datetime import datetime
from pathlib import Path

def setup_logging(log_file):
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )

def file_hash(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            h.update(chunk)
    return h.hexdigest()

def should_copy(src_file, dest_file):
    if not dest_file.exists():
        return True
    if src_file.stat().st_size != dest_file.stat().st_size:
        return True
    if src_file.stat().st_mtime > dest_file.stat().st_mtime + 1:
        return True
    return False

def backup_folder(source, dest, dry_run=False):
    source = Path(source)
    dest = Path(dest)
    copied = 0
    skipped = 0
    total_size = 0

    if not source.exists():
        logging.error(f"Source does not exist: {source}")
        return

    for root, dirs, files in os.walk(source):
        for file in files:
            src_file = Path(root) / file
            rel_path = src_file.relative_to(source)
            dest_file = dest / rel_path

            if should_copy(src_file, dest_file):
                size = src_file.stat().st_size
                total_size += size
                if dry_run:
                    logging.info(f"[DRY-RUN] Would copy: {rel_path} ({size} bytes)")
                else:
                    dest_file.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src_file, dest_file)
                    logging.info(f"Copied: {rel_path}")
                copied += 1
            else:
                skipped += 1
                logging.info(f"Skipped (unchanged): {rel_path}")

    logging.info(f"Done. Copied: {copied}, Skipped: {skipped}, Total copied size: {total_size} bytes")

def create_zip(source, dest_folder):
    source = Path(source)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    zip_path = Path(dest_folder) / f"backup_{timestamp}.zip"
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for root, dirs, files in os.walk(source):
            for file in files:
                full = Path(root) / file
                z.write(full, full.relative_to(source))
    logging.info(f"Created ZIP backup: {zip_path}")
    return zip_path

def rotate_backups(dest_folder, keep):
    dest = Path(dest_folder)
    if not dest.exists():
        return
    backups = sorted([p for p in dest.iterdir() if p.name.startswith("backup_")], key=lambda p: p.stat().st_mtime)
    if len(backups) > keep:
        to_delete = backups[:len(backups) - keep]
        for old in to_delete:
            if old.is_dir():
                shutil.rmtree(old)
            else:
                old.unlink()
            logging.info(f"Deleted old backup (rotation): {old.name}")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Folder Backup / Sync Tool")
    p.add_argument("--source", required=True, help="Source folder to backup")
    p.add_argument("--dest", required=True, help="Destination folder")
    p.add_argument("--dry-run", action="store_true", help="Show what would be copied, don't actually copy")
    p.add_argument("--zip", action="store_true", help="Create compressed ZIP backup instead of folder copy")
    p.add_argument("--keep", type=int, default=5, help="How many old backups to keep (default 5)")
    p.add_argument("--log", default="backup.log", help="Log file name")
    args = p.parse_args()

    setup_logging(args.log)

    if args.zip:
        create_zip(args.source, args.dest)
        rotate_backups(args.dest, args.keep)
    else:
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        dest_with_time = Path(args.dest) / f"backup_{timestamp}"
        if args.dry_run:
            logging.info(f"Dry-run: Source={args.source} Dest={args.dest}")
            backup_folder(args.source, args.dest, dry_run=True)
        else:
            logging.info(f"Backup: Source={args.source} Dest={dest_with_time}")
            backup_folder(args.source, dest_with_time, dry_run=False)
            rotate_backups(args.dest, args.keep)

    print("\nBackup finished. Check backup.log for details.")
