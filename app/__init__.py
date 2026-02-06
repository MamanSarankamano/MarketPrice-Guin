from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from dotenv import load_dotenv
import os

# Charger les variables d'environnement
load_dotenv()

# Initialiser les extensions
db = SQLAlchemy()
login_manager = LoginManager()

@login_manager.user_loader
def load_user(user_id):
    """Callback pour charger un utilisateur depuis la session"""
    from app.models import User
    # Utiliser la session SQLAlchemy moderne plutôt que Query.get (déprécié)
    return db.session.get(User, int(user_id))

from flask import request, jsonify, redirect, url_for

@login_manager.unauthorized_handler
def unauthorized():
    """Gérer les accès non autorisés"""
    if request.path.startswith('/api'):
        return jsonify({'success': False, 'message': 'Authentification requise'}), 401
    return redirect(url_for('auth.login'))

def create_app():
    """Factory function pour créer l'application Flask"""
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
        'DATABASE_URL', 
        'sqlite:///marketprice.db'
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialiser les extensions avec l'app
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Veuillez vous connecter pour accéder à cette page.'
    
    # Enregistrer les blueprints
    from app.routes import main_bp
    from app.auth import auth_bp
    from app.api import api_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(api_bp, url_prefix='/api')
    
    # Créer les tables de la base de données
    with app.app_context():
        db.create_all()
    
    return app

