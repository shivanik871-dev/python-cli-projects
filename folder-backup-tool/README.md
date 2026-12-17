# Folder Backup / Sync Tool

A simple CLI tool to backup a folder to another location. Real-world sysadmin automation utility.

## Features
- Backup a folder to another location (local / mounted drive)
- Incremental backup: creates timestamped folder `backup_YYYY-MM-DD_HH-MM-SS` each time
- Copies only new / changed files (checks size + modified time)
- Dry-run mode: shows what would be copied without copying
- Logging: all actions saved to `backup.log`
- Compress backups to ZIP
- Rotate old backups: keeps only last N backups (default 5)

## How to Run

### 1. Dry-Run (safe test, copies nothing)
python main.py --source test_source --dest test_backup --dry-run

### 2. Real Backup (creates timestamped folder)
python main.py --source test_source --dest test_backup

### 3. ZIP Backup
python main.py --source test_source --dest test_backup --zip

### 4. Keep only last 3 backups (rotation)
python main.py --source test_source --dest test_backup --keep 3

### 5. Custom Log File
python main.py --source test_source --dest test_backup --log mybackup.log

## Example - Real Folder
python main.py --source "C:/Users/YourName/Documents" --dest "D:/MyBackup"

## Files Created
- main.py - Backup tool
- backup.log - Log of all backups
- test_backup/backup_YYYY-MM-DD_HH-MM-SS/ - Timestamped backups
- test_backup/backup_YYYY-MM-DD_HH-MM-SS.zip - ZIP backup

## Tech Used
- Python, argparse, pathlib, shutil, hashlib, zipfile, logging
