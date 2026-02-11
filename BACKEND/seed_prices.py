
from app import create_app, db
from app.models import Produit, Marche, PriceEntry, User
from datetime import datetime, timedelta
import random

app = create_app()

print("🌱 Ajout de relevés de prix réalistes...")

with app.app_context():
    # Récupérer les données existantes
    produits = Produit.query.all()
    marches = Marche.query.all()
    
    if not produits or not marches:
        print("❌ Marchés ou produits introuvables. Lancez d'abord seed_db.py.")
        exit(1)

    # Vider les anciens relevés pour avoir du "frais"
    # PriceEntry.query.delete()
    
    releves_ajoutes = 0
    now = datetime.utcnow()
    
    # Générer au moins 15 relevés
    for i in range(15):
        p = random.choice(produits)
        m = random.choice(marches)
        
        # Simuler des prix réalistes basés sur les catégories
        prix_base = 0
        if "Riz" in p.nom: prix_base = random.randint(300000, 350000)
        elif "Huile" in p.nom: prix_base = random.randint(18000, 25000)
        elif "Pomme de terre" in p.nom: prix_base = random.randint(12000, 15000)
        elif "Viande" in p.nom: prix_base = random.randint(60000, 75000)
        elif "Poulet" in p.nom: prix_base = random.randint(45000, 55000)
        else: prix_base = random.randint(5000, 40000)
        
        # Créer le relevé
        releve = PriceEntry(
            produit_id=p.id,
            marche_id=m.id,
            prix=float(prix_base),
            date=(now - timedelta(days=random.randint(0, 3))).date(),
            source='Relevé officiel',
            is_validated=True,
            notes='Vérifié par la plateforme'
        )
        db.session.add(releve)
        releves_ajoutes += 1

    db.session.commit()
    print(f"✅ {releves_ajoutes} relevés de prix ajoutés avec succès !")
