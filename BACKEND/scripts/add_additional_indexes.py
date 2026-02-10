#!/usr/bin/env python3
"""Create additional indexes to improve common queries."""
import sqlite3
import os

db_path = os.getenv('DATABASE_PATH', os.path.join('instance','marketprice.db'))
if not os.path.exists(db_path):
    print('DB not found at', db_path)
    raise SystemExit(1)

conn = sqlite3.connect(db_path)
cur = conn.cursor()
try:
    cur.execute('CREATE INDEX IF NOT EXISTS idx_price_entries_prod_date ON price_entries (produit_id, date)')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_price_entries_marche_date ON price_entries (marche_id, date)')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_price_entries_prix ON price_entries (prix)')
    conn.commit()
    print('Indexes created or already exist')
except Exception as e:
    print('Failed to create indexes:', e)
finally:
    conn.close()
