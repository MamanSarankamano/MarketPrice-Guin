import sqlite3
import os

path = os.path.join('instance','marketprice.db')
out = []
if os.path.exists(path):
    conn = sqlite3.connect(path)
    c = conn.cursor()
    c.execute("SELECT name FROM sqlite_master WHERE type='table'")
    out = c.fetchall()
    conn.close()
else:
    out = ['NO FILE']

with open('scripts/instance_tables.txt', 'w', encoding='utf-8') as f:
    f.write(str(out))

print('Wrote scripts/instance_tables.txt')
