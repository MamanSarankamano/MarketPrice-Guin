#!/usr/bin/env python3
import sqlite3, os

paths = ['marketprice.db', os.path.join('instance','marketprice.db')]
out_lines = []
for p in paths:
    exists = os.path.exists(p)
    out_lines.append(f'PATH: {p} EXISTS: {exists}')
    if exists:
        try:
            conn = sqlite3.connect(p)
            c = conn.cursor()
            c.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = c.fetchall()
            out_lines.append(f'TABLES: {tables}')
            conn.close()
        except Exception as e:
            out_lines.append(f'ERROR: {e}')

txt = '\n'.join(out_lines)
print(txt)
with open('scripts/db_inspect_output.txt','w',encoding='utf-8') as f:
    f.write(txt)
