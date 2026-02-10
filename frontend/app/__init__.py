"""
Factory Flask pour le Frontend
MarketPrice Guinée
"""
from flask import Flask
import sys
import os

# Ajouter le répertoire parent au path pour importer config
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config

def create_app():
    """Créer et configurer l'application Flask frontend"""
    
    # Calculer le chemin absolu vers le dossier de l'application
    app_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Définir les chemins vers templates et static
    template_folder = os.path.join(app_dir, 'templates')
    static_folder = os.path.join(app_dir, 'static')
    
    # Vérifier que les dossiers existent
    if not os.path.exists(template_folder):
        print(f"⚠️  ATTENTION: Le dossier templates n'existe pas: {template_folder}")
    if not os.path.exists(static_folder):
        print(f"⚠️  ATTENTION: Le dossier static n'existe pas: {static_folder}")
        
    app = Flask(__name__,
                template_folder=template_folder,
                static_folder=static_folder)
    
    app.config.from_object(Config)
    
    # Enregistrer les blueprints
    from app.routes import main_bp, auth_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    
    return app
