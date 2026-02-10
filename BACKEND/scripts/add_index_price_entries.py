#!/usr/bin/env python3
"""Create helpful DB indexes to speed up /api/prix queries."""
import sqlite3
import os

db_path = os.getenv('DATABASE_PATH', os.path.join('instance','marketprice.db'))
if not os.path.exists(db_path):
    print('DB not found at', db_path)
    raise SystemExit(1)

conn = sqlite3.connect(db_path)
cur = conn.cursor()
try:
    cur.execute('CREATE INDEX IF NOT EXISTS idx_price_entries_prod_marche_date ON price_entries (produit_id, marche_id, date)')
    conn.commit()
    print('Index created or already exists: idx_price_entries_prod_marche_date')
except Exception as e:
    print('Failed to create index:', e)
finally:
    conn.close()
