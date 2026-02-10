#!/usr/bin/env python3
import os
import sys
from pathlib import Path

# Ensure project root is on sys.path
root = Path(__file__).parent.parent
sys.path.insert(0, str(root))

os.environ.setdefault('DATABASE_URL', 'sqlite:///instance/marketprice.db')

from app import create_app, db

def main():
    app = create_app()
    with app.app_context():
        db.create_all()
        print('Tables created (if not existing) in instance/marketprice.db')

if __name__ == '__main__':
    main()
