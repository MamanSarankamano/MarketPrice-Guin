
from app import create_app, db
from app.models import Produit, Marche, PriceEntry, User
from datetime import datetime
import random

app = create_app()

print("🌱 Début du peuplement de la base de données...")

with app.app_context():
    # 1. PRODUITS
    produits_data = [
        {"nom": "Riz Importé 25% brisure", "categorie": "Céréales", "unite": "sac 50kg"},
        {"nom": "Riz du Pays (Local)", "categorie": "Céréales", "unite": "sac 50kg"},
        {"nom": "Huile Rouge (Palme)", "categorie": "Huiles", "unite": "litre"},
        {"nom": "Huile d'arachide", "categorie": "Huiles", "unite": "litre"},
        {"nom": "Sucre Granulé", "categorie": "Epicerie", "unite": "sac 50kg"},
        {"nom": "Pomme de terre", "categorie": "Légumes", "unite": "kg"},
        {"nom": "Oignon Importé", "categorie": "Légumes", "unite": "kg"},
        {"nom": "Tomate fraîche", "categorie": "Légumes", "unite": "kg"},
        {"nom": "Piment frais", "categorie": "Epices", "unite": "tas"},
        {"nom": "Aubergine violette", "categorie": "Légumes", "unite": "tas"},
        {"nom": "Banane plantain", "categorie": "Fruits", "unite": "régime"},
        {"nom": "Viande de Boeuf (Sans os)", "categorie": "Viandes", "unite": "kg"},
        {"nom": "Poulet de chair", "categorie": "Viandes", "unite": "unité"},
        {"nom": "Poisson Chinchard", "categorie": "Poissons", "unite": "kg"},
        {"nom": "Fonio blanc", "categorie": "Céréales", "unite": "kg"},
        {"nom": "Manioc frais", "categorie": "Légumes", "unite": "tas"},
        {"nom": "Gombo frais", "categorie": "Légumes", "unite": "tas"},
        {"nom": "Sel iodé", "categorie": "Epicerie", "unite": "sachet"},
        {"nom": "Lait en poudre", "categorie": "Epicerie", "unite": "kg"},
        {"nom": "Mangue (Saison)", "categorie": "Fruits", "unite": "tas"},
    ]

    for p_data in produits_data:
        if not Produit.query.filter_by(nom=p_data["nom"]).first():
            p = Produit(**p_data)
            db.session.add(p)
    
    print(f"✅ {len(produits_data)} produits traités.")

    # 2. MARCHÉS
    marches_data = [
        {"nom": "Marché Madina", "ville": "Conakry", "region": "Conakry", "type_marche": "urbain"},
        {"nom": "Marché Niger", "ville": "Conakry", "region": "Conakry", "type_marche": "urbain"},
        {"nom": "Marché Taouyah", "ville": "Conakry", "region": "Conakry", "type_marche": "urbain"},
        {"nom": "Marché Central", "ville": "Boke", "region": "Boke", "type_marche": "urbain"},
        {"nom": "Marché Kamsar", "ville": "Kamsar", "region": "Boke", "type_marche": "urbain"},
        {"nom": "Marché Foulasso", "ville": "Kindia", "region": "Kindia", "type_marche": "urbain"},
        {"nom": "Marché Km36", "ville": "Coyah", "region": "Kindia", "type_marche": "péri-urbain"},
        {"nom": "Marché Poudrière", "ville": "Mamou", "region": "Mamou", "type_marche": "urbain"},
        {"nom": "Marché Central", "ville": "Faranah", "region": "Faranah", "type_marche": "rural"},
        {"nom": "Marché Dibida", "ville": "Kankan", "region": "Kankan", "type_marche": "urbain"},
        {"nom": "Marché Lofèba", "ville": "Kankan", "region": "Kankan", "type_marche": "urbain"},
        {"nom": "Marché Central", "ville": "Labe", "region": "Labe", "type_marche": "urbain"},
        {"nom": "Marché Sassé", "ville": "Labe", "region": "Labe", "type_marche": "urbain"},
        {"nom": "Marché Central", "ville": "Nzerekore", "region": "Nzerekore", "type_marche": "urbain"},
        {"nom": "Marché Mohomou", "ville": "Nzerekore", "region": "Nzerekore", "type_marche": "urbain"},
    ]

    for m_data in marches_data:
        if not Marche.query.filter_by(nom=m_data["nom"], ville=m_data["ville"]).first():
            m = Marche(**m_data)
            db.session.add(m)
            
    print(f"✅ {len(marches_data)} marchés traités.")

    # 3. UTILISATEUR ADMIN (optionnel)
    if not User.query.filter_by(username="admin").first():
        admin = User(username="admin", email="admin@marketprice.gn", role="admin")
        admin.set_password("admin123")
        db.session.add(admin)
        print("✅ Utilisateur 'admin' créé (mdp: admin123)")

    db.session.commit()
    print("🚀 Base de données peuplée avec succès !")
