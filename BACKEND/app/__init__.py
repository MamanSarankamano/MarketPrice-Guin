from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_caching import Cache
from dotenv import load_dotenv
import os
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from sqlalchemy import event
import time

# CORS pour permettre les requêtes du frontend
try:
    from flask_cors import CORS
    CORS_AVAILABLE = True
except ImportError:
    CORS_AVAILABLE = False
    print("ATTENTION: flask-cors n'est pas installé. Installez-le avec: pip install flask-cors")

# Charger les variables d'environnement
load_dotenv()

# Initialiser les extensions
db = SQLAlchemy()
login_manager = LoginManager()
migrate = Migrate()
cache = Cache()
limiter = Limiter(key_func=get_remote_address)

@login_manager.user_loader
def load_user(user_id):
    """Callback pour charger un utilisateur depuis la session"""
    from app.models import User
    return db.session.get(User, int(user_id))

@login_manager.unauthorized_handler
def unauthorized():
    """Toujours retourner du JSON pour les accès non autorisés"""
    return jsonify({'success': False, 'message': 'Authentification requise'}), 401

def create_app():
    """Factory function pour créer l'application Flask (backend API uniquement)"""
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
        'DATABASE_URL', 
        'sqlite:///marketprice_v2.db'
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SQLALCHEMY_ECHO'] = os.getenv('SQLALCHEMY_ECHO', 'False').lower() == 'true'
    # Cache configuration
    app.config['CACHE_TYPE'] = os.getenv('CACHE_TYPE', 'SimpleCache')
    app.config['CACHE_DEFAULT_TIMEOUT'] = int(os.getenv('CACHE_DEFAULT_TIMEOUT', '60'))
    # Redis support
    if app.config['CACHE_TYPE'] in ('RedisCache', 'redis') or os.getenv('REDIS_URL'):
        app.config['CACHE_TYPE'] = 'RedisCache'
        app.config['CACHE_REDIS_URL'] = os.getenv('REDIS_URL', os.getenv('REDIS_URI', 'redis://localhost:6379/0'))
    
    # Désactiver CSRF globalement (API JSON pure — CSRF ne protège que les formulaires HTML)
    app.config['WTF_CSRF_ENABLED'] = False

    # Initialiser les extensions avec l'app
    db.init_app(app)
    migrate.init_app(app, db)
    cache.init_app(app)
    limiter.init_app(app)
    login_manager.init_app(app)
    
    # Configuration CORS pour permettre les requêtes du frontend
    if CORS_AVAILABLE:
        CORS(app, 
             origins=['http://localhost:3000', 'http://127.0.0.1:3000'],
             supports_credentials=True,
             allow_headers=['Content-Type', 'Authorization'],
             methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'])
        print("INFO: CORS configuré pour le frontend sur le port 3000")
    
    
    # Enregistrer les blueprints (API uniquement)
    from app.auth import auth_bp
    from app.api import api_bp
    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(api_bp, url_prefix='/api')

    # --- Gestionnaires d'erreurs globaux ---
    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({'success': False, 'error': 'Requête invalide', 'detail': str(e)}), 400

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({'success': False, 'error': 'Ressource non trouvée'}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({'success': False, 'error': 'Méthode HTTP non autorisée'}), 405

    @app.errorhandler(429)
    def rate_limit_exceeded(e):
        return jsonify({'success': False, 'error': 'Trop de requêtes, réessayez plus tard'}), 429

    @app.errorhandler(500)
    def internal_error(e):
        db.session.rollback()
        app.logger.error(f"Erreur interne: {e}")
        return jsonify({'success': False, 'error': 'Erreur interne du serveur'}), 500

    # Expose basic Prometheus metrics endpoint
    @app.route('/metrics')
    def metrics():
        return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

    # Health check endpoint
    @app.route('/health')
    def health():
        return jsonify({'status': 'ok', 'message': 'MarketPrice API is running'}), 200

    # Register slow query logging if requested
    slow_ms = int(os.getenv('SLOW_QUERY_THRESHOLD_MS', '500'))
    try:
        engine = db.get_engine(app)
        @event.listens_for(engine, "before_cursor_execute")
        def before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
            context._query_start_time = time.time()

        @event.listens_for(engine, "after_cursor_execute")
        def after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
            total = (time.time() - getattr(context, '_query_start_time', time.time())) * 1000.0
            if total > slow_ms:
                app.logger.warning(f"Slow query: {total:.2f} ms -- {statement} -- params={parameters}")
    except Exception:
        pass
    
    return app

