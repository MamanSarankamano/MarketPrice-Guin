"""
Script d'initialisation des données de base
Créer les produits et marchés de référence pour la Guinée
"""
# -*- coding: utf-8 -*-
import sys
import io
from pathlib import Path

# Configurer l'encodage UTF-8 pour la sortie console
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# Ajouter le répertoire racine au PYTHONPATH
root_dir = Path(__file__).parent.parent
sys.path.insert(0, str(root_dir))

from app import create_app, db
from app.models import Produit, Marche, User

def init_data():
    """Initialiser les données de base"""
    app = create_app()
    
    with app.app_context():
        # Créer les produits de base
        produits = [
            {'nom': 'Riz', 'categorie': 'céréales', 'unite': 'kg'},
            {'nom': 'Huile de palme', 'categorie': 'huiles', 'unite': 'litre'},
            {'nom': 'Oignon', 'categorie': 'légumes', 'unite': 'kg'},
            {'nom': 'Pomme de terre', 'categorie': 'légumes', 'unite': 'kg'},
            {'nom': 'Manioc', 'categorie': 'tubercules', 'unite': 'kg'},
            {'nom': 'Fonio', 'categorie': 'céréales', 'unite': 'kg'},
            {'nom': 'Tomate', 'categorie': 'légumes', 'unite': 'kg'},
            {'nom': 'Arachide', 'categorie': 'légumineuses', 'unite': 'kg'},
            {'nom': 'Sucre', 'categorie': 'épicerie', 'unite': 'kg'},
            {'nom': 'Sel', 'categorie': 'épicerie', 'unite': 'kg'},
        ]
        
        for p_data in produits:
            produit = Produit.query.filter_by(nom=p_data['nom']).first()
            if not produit:
                produit = Produit(**p_data)
                db.session.add(produit)
                print(f"[OK] Produit cree: {p_data['nom']}")
        
        # Créer les marchés de référence
        marches = [
            {'nom': 'Marché de Madina', 'ville': 'Conakry', 'region': 'Conakry', 'type_marche': 'urbain'},
            {'nom': 'Marché du Niger', 'ville': 'Conakry', 'region': 'Conakry', 'type_marche': 'urbain'},
            {'nom': 'Marché de Cosa', 'ville': 'Conakry', 'region': 'Conakry', 'type_marche': 'urbain'},
            {'nom': 'Marché de Km36', 'ville': 'Kindia', 'region': 'Kindia', 'type_marche': 'urbain'},
            {'nom': 'Marché central de Kankan', 'ville': 'Kankan', 'region': 'Kankan', 'type_marche': 'urbain'},
            {'nom': 'Marché central de Labé', 'ville': 'Labé', 'region': 'Labé', 'type_marche': 'urbain'},
            {'nom': 'Marché central de N\'Zérékoré', 'ville': 'N\'Zérékoré', 'region': 'N\'Zérékoré', 'type_marche': 'urbain'},
        ]
        
        for m_data in marches:
            marche = Marche.query.filter_by(nom=m_data['nom']).first()
            if not marche:
                marche = Marche(**m_data)
                db.session.add(marche)
                print(f"[OK] Marche cree: {m_data['nom']}")
        
        # Créer un utilisateur admin par défaut
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@marketprice.gn',
                role='admin'
            )
            admin.set_password('admin123')  # À changer en production !
            db.session.add(admin)
            print("[OK] Utilisateur admin cree (username: admin, password: admin123)")
        
        db.session.commit()
        print("\n[OK] Initialisation terminee avec succes !")

if __name__ == '__main__':
    init_data()

