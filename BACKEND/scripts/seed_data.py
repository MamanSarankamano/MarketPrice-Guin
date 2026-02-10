
"""
Script pour peupler la base de données avec des données de test (Prix, Utilisateurs additionnels)
Utilise les produits et marchés existants (créés par init_data.py)
"""
import sys
import io
import random
from datetime import datetime, timedelta
from pathlib import Path

# Configurer l'encodage UTF-8 pour la sortie console
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# Ajouter le répertoire racine au PYTHONPATH
root_dir = Path(__file__).parent.parent
sys.path.insert(0, str(root_dir))

from app import create_app, db
from app.models import Produit, Marche, PriceEntry, User

def seed_data():
    app = create_app()
    with app.app_context():
        print("Initialisation des données de test...")
        
        # S'assurer que les produits/marchés existent
        produits = Produit.query.all()
        marches = Marche.query.all()
        
        if not produits or not marches:
            print("ERREUR: Veuillez d'abord exécuter 'python scripts/init_data.py' pour créer les produits et marchés.")
            return

        # Créer quelques utilisateurs contributeurs
        users = []
        for i in range(1, 4):
            u = User.query.filter_by(username=f'user{i}').first()
            if not u:
                u = User(username=f'user{i}', email=f'user{i}@test.com', role='contributor')
                u.set_password('password123')
                db.session.add(u)
                users.append(u)
                print(f"[OK] User cree: user{i}")
            else:
                users.append(u)
        
        db.session.commit()

        # Générer des prix aléatoires sur les 30 derniers jours
        entries_count = 0
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        for date_offset in range(31):
            current_date = start_date + timedelta(days=date_offset)
            
            # Pour chaque jour, ajouter des prix pour quelques produits dans quelques marchés
            for _ in range(5): # 5 entrées par jour
                produit = random.choice(produits)
                marche = random.choice(marches)
                user = random.choice(users)
                
                # Variation de prix aléatoire (base +/- 20%)
                base_price = 5000 if produit.categorie != 'huiles' else 20000 
                variation = random.uniform(0.8, 1.2)
                prix = round(base_price * variation / 100) * 100 # Arrondi à 100 GNF près
                
                entry = PriceEntry(
                    produit_id=produit.id,
                    marche_id=marche.id,
                    prix=prix,
                    date=current_date.date(),
                    user_id=user.id,
                    source='manual',
                    is_validated=True, # On valide directement pour les tests
                    validation_count=1
                )
                db.session.add(entry)
                entries_count += 1
        
        db.session.commit()
        print(f"\n[OK] {entries_count} entrées de prix ajoutées pour les 30 derniers jours.")

if __name__ == '__main__':
    seed_data()
