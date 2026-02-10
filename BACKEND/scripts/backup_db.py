"""Backup simple de la base SQLite (copie du fichier DB vers backups/).
Usage: python scripts/backup_db.py
"""
from pathlib import Path
from datetime import datetime
import shutil

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / 'marketprice.db'
# If you store DB in instance/marketprice.db, adjust accordingly
ALT_DB_PATH = BASE_DIR / 'instance' / 'marketprice.db'
BACKUP_DIR = BASE_DIR / 'backups'

def find_db_path():
    if DB_PATH.exists():
        return DB_PATH
    if ALT_DB_PATH.exists():
        return ALT_DB_PATH
    raise FileNotFoundError('No SQLite DB found at expected locations')


def backup():
    db = find_db_path()
    BACKUP_DIR.mkdir(exist_ok=True)
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    dest = BACKUP_DIR / f'marketprice_{ts}.db'
    shutil.copy2(db, dest)
    print(f'Backup created: {dest}')
    return dest


if __name__ == '__main__':
    backup()
