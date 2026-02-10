"""Restore simple: restore the most recent backup.
Usage: python scripts/restore_db.py [backup-file]
If no argument provided, restores the latest file in backups/.
"""
from pathlib import Path
import shutil
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
ALT_DB_PATH = BASE_DIR / 'instance' / 'marketprice.db'
DB_PATH = BASE_DIR / 'marketprice.db'
BACKUP_DIR = BASE_DIR / 'backups'


def latest_backup():
    files = sorted(BACKUP_DIR.glob('marketprice_*.db'))
    if not files:
        raise FileNotFoundError('No backups found in backups/')
    return files[-1]


def restore(src_path=None):
    if src_path:
        src = Path(src_path)
        if not src.exists():
            raise FileNotFoundError(f'Backup not found: {src}')
    else:
        src = latest_backup()

    # Prefer instance DB path if exists
    dest = ALT_DB_PATH if ALT_DB_PATH.exists() or not DB_PATH.exists() else DB_PATH
    shutil.copy2(src, dest)
    print(f'Restored {src} -> {dest}')
    return dest


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else None
    restore(arg)
