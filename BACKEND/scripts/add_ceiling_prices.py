"""
Script pour ajouter les marchés régionaux et les données de prix plafonds
"""
# -*- coding: utf-8 -*-
import sys
import io
from pathlib import Path
from datetime import datetime, date

# Configurer l'encodage UTF-8 pour la sortie console
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# Ajouter le répertoire racine au PYTHONPATH
root_dir = Path(__file__).parent.parent
sys.path.insert(0, str(root_dir))

from app import create_app, db
from app.models import Produit, Marche, PriceEntry, User

def add_data():
    app = create_app()
    
    with app.app_context():
        # S'assurer que les tables existent
        db.create_all()
        
        # 1. S'assurer que l'utilisateur admin existe
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@marketprice.gn',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("[OK] Utilisateur admin cree")

        # 2. Définir les marchés par région
        regions_marches = [
            {'nom': 'Marché de Madina', 'ville': 'Conakry', 'region': 'Conakry', 'type_marche': 'urbain'},
            {'nom': 'Marché Central de Boké', 'ville': 'Boké', 'region': 'Boke', 'type_marche': 'urbain'},
            {'nom': 'Marché de Km36', 'ville': 'Kindia', 'region': 'Kindia', 'type_marche': 'urbain'},
            {'nom': 'Marché de Mamou', 'ville': 'Mamou', 'region': 'Mamou', 'type_marche': 'urbain'},
            {'nom': 'Marché de Faranah', 'ville': 'Faranah', 'region': 'Faranah', 'type_marche': 'urbain'},
            {'nom': 'Marché central de Kankan', 'ville': 'Kankan', 'region': 'Kankan', 'type_marche': 'urbain'},
            {'nom': 'Marché central de Labé', 'ville': 'Labé', 'region': 'Labe', 'type_marche': 'urbain'},
            {'nom': 'Marché central de N\'Zérékoré', 'ville': 'N\'Zérékoré', 'region': 'Nzerekore', 'type_marche': 'urbain'},
        ]

        marche_objs = {}
        for m_data in regions_marches:
            marche = Marche.query.filter_by(nom=m_data['nom']).first()
            if not marche:
                marche = Marche(**m_data)
                db.session.add(marche)
                db.session.commit()
                print(f"[OK] Marche cree: {m_data['nom']} ({m_data['region']})")
            marche_objs[m_data['region']] = marche

        # 3. Définir les produits
        produits_data = [
            {'nom': 'Riz', 'categorie': 'céréales', 'unite': 'kg'},
            {'nom': 'Huile de palme', 'categorie': 'huiles', 'unite': 'litre'},
            {'nom': 'Oignon', 'categorie': 'légumes', 'unite': 'kg'},
            {'nom': 'Sucre', 'categorie': 'épicerie', 'unite': 'kg'},
            {'nom': 'Pomme de terre', 'categorie': 'légumes', 'unite': 'kg'},
            {'nom': 'Manioc', 'categorie': 'tubercules', 'unite': 'kg'},
            {'nom': 'Fonio', 'categorie': 'céréales', 'unite': 'kg'},
            {'nom': 'Tomate', 'categorie': 'légumes', 'unite': 'kg'},
            {'nom': 'Arachide', 'categorie': 'légumineuses', 'unite': 'kg'},
            {'nom': 'Sel', 'categorie': 'épicerie', 'unite': 'kg'},
        ]
        
        produit_objs = {}
        for p_data in produits_data:
            p = Produit.query.filter_by(nom=p_data['nom']).first()
            if not p:
                p = Produit(**p_data)
                db.session.add(p)
                db.session.commit()
                print(f"[OK] Produit cree: {p_data['nom']}")
            produit_objs[p_data['nom']] = p

        # 4. Ajouter des "Prix Plafonds" exhaustifs
        prix_data = [
            ('Riz', 8500),
            ('Sucre', 12000),
            ('Huile de palme', 15000),
            ('Oignon', 10000),
            ('Pomme de terre', 12500),
            ('Manioc', 5000),
            ('Fonio', 18000),
            ('Tomate', 15000),
            ('Arachide', 14000),
            ('Sel', 5000),
        ]

        today = date.today()
        count = 0
        for reg, marche in marche_objs.items():
            for prod_nom, base_prix in prix_data:
                if prod_nom in produit_objs:
                    # Simulation de variation régionale pour le réalisme
                    # On utilise un décalage déterministe basé sur le nom de la région
                    offset = sum(ord(c) for c in reg) % 1000
                    prix_final = base_prix + (offset - 500)
                    
                    # Arrondir à la centaine la plus proche pour les GNF
                    prix_final = round(prix_final / 100) * 100
                    
                    # Vérifier si l'entrée existe déjà pour aujourd'hui
                    existing = PriceEntry.query.filter_by(
                        produit_id=produit_objs[prod_nom].id,
                        marche_id=marche.id,
                        date=today
                    ).first()
                    
                    if not existing:
                        entry = PriceEntry(
                            produit_id=produit_objs[prod_nom].id,
                            marche_id=marche.id,
                            prix=prix_final,
                            date=today,
                            source='official',
                            user_id=admin.id,
                            is_validated=True,
                            notes='Prix plafond officiel'
                        )
                        db.session.add(entry)
                        count += 1
        
        db.session.commit()
        print(f"\n[OK] {count} nouvelles entrées de prix exhaustives ajoutées !")

if __name__ == '__main__':
    add_data()
