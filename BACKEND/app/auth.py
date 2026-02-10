"""
Module d'authentification API pour MarketPrice Guinée
Toutes les réponses sont en JSON (pas de templates HTML)
"""
from flask import Blueprint, request, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User
from sqlalchemy.exc import IntegrityError

auth_bp = Blueprint('auth', __name__)

# Liste blanche des rôles autorisés à l'inscription (pas d'admin !)
ALLOWED_ROLES = {'user', 'contributor', 'commercant', 'ong'}


@auth_bp.route('/register', methods=['POST'])
def register():
    """API d'inscription — retourne du JSON uniquement"""
    data = request.get_json(silent=True)
    if not data:
        return jsonify({'success': False, 'message': 'Corps de requête JSON requis'}), 400

    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    password_confirm = data.get('password_confirm')
    role = data.get('role', 'user')

    # Validation
    if not username or not email or not password:
        return jsonify({'success': False, 'message': 'Champs requis : username, email, password'}), 400

    if password_confirm and password != password_confirm:
        return jsonify({'success': False, 'message': 'Les mots de passe ne correspondent pas'}), 400

    # Restreindre les rôles autorisés
    if role not in ALLOWED_ROLES:
        return jsonify({'success': False, 'message': f'Rôle non autorisé. Rôles valides : {", ".join(sorted(ALLOWED_ROLES))}'}), 403

    if User.query.filter_by(username=username).first():
        return jsonify({'success': False, 'message': "Ce nom d'utilisateur existe déjà"}), 409

    if User.query.filter_by(email=email).first():
        return jsonify({'success': False, 'message': 'Cet email est déjà utilisé'}), 409

    try:
        user = User(username=username, email=email, role=role)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return jsonify({
            'success': True,
            'message': 'Inscription réussie',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'role': user.role
            }
        }), 201
    except IntegrityError:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'Conflit de données (utilisateur ou email déjà existant)'}), 409
    except Exception:
        db.session.rollback()
        return jsonify({'success': False, 'message': "Erreur lors de l'inscription"}), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """API de connexion — retourne du JSON uniquement"""
    if current_user.is_authenticated:
        return jsonify({
            'success': True,
            'message': 'Déjà connecté',
            'user': {
                'id': current_user.id,
                'username': current_user.username,
                'role': current_user.role
            }
        }), 200

    data = request.get_json(silent=True)
    if not data:
        return jsonify({'success': False, 'message': 'Corps de requête JSON requis'}), 400

    username = data.get('username')
    password = data.get('password')
    remember = data.get('remember', False)

    if not username or not password:
        return jsonify({'success': False, 'message': 'Champs requis : username, password'}), 400

    user = User.query.filter_by(username=username).first()

    if user and user.check_password(password):
        if not user.is_active:
            return jsonify({'success': False, 'message': 'Votre compte est désactivé'}), 403

        login_user(user, remember=remember)
        return jsonify({
            'success': True,
            'message': f'Bienvenue, {user.username} !',
            'user': {
                'id': user.id,
                'username': user.username,
                'role': user.role
            }
        }), 200
    else:
        return jsonify({'success': False, 'message': "Nom d'utilisateur ou mot de passe incorrect"}), 401


@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    """API de déconnexion — retourne du JSON uniquement"""
    logout_user()
    return jsonify({'success': True, 'message': 'Déconnexion réussie'}), 200
