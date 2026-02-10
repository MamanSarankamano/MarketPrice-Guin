
from app import create_app, db
from app.models import PriceEntry
from sqlalchemy.orm import selectinload
import sys

app = create_app()

with app.app_context():
    print("Querying PriceEntry with selectinload...")
    try:
        entries = PriceEntry.query.options(selectinload(PriceEntry.produit), selectinload(PriceEntry.marche)).limit(5).all()
        print(f"Success! Found {len(entries)} entries.")
        for e in entries:
            print(f"- {e.produit.nom} : {e.marche.nom} : {e.prix}")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
