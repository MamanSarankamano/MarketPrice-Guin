#!/usr/bin/env python3
import sqlite3
import os

paths = ['marketprice.db', os.path.join('instance','marketprice.db'), os.path.join('.', 'marketprice.db')]

for p in paths:
    print('CHECK', p, os.path.exists(p))
    if os.path.exists(p):
        conn = sqlite3.connect(p)
        c = conn.cursor()
        c.execute("SELECT name FROM sqlite_master WHERE type='table'")
        print(' TABLES:', c.fetchall())
        conn.close()
