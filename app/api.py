from flask import Blueprint, jsonify, request
from app import db
from app.models import Produit, Marche, PriceEntry, User
from datetime import datetime
from flask_login import login_required, current_user, login_user, logout_user
from sqlalchemy.exc import IntegrityError

api_bp = Blueprint('api', __name__)

# --- Authentication Endpoints ---

@api_bp.route('/auth/register', methods=['POST'])
def api_register():
    """API pour l'inscription des utilisateurs"""
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('email') or not data.get('password'):
        return jsonify({'success': False, 'message': 'Données manquantes'}), 400
        
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'success': False, 'message': 'Nom d\'utilisateur déjà pris'}), 409
        
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'success': False, 'message': 'Email déjà utilisé'}), 409
        
    try:
        user = User(
            username=data['username'],
            email=data['email'],
            role=data.get('role', 'user')
        )
        user.set_password(data['password'])
        db.session.add(user)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Inscription réussie', 'user_id': user.id}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500


@api_bp.route('/auth/login', methods=['POST'])
def api_login():
    """API pour la connexion"""
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'success': False, 'message': 'Données manquantes'}), 400
        
    user = User.query.filter_by(username=data['username']).first()
    
    if user and user.check_password(data['password']):
        login_user(user)
        return jsonify({
            'success': True, 
            'message': 'Connexion réussie',
            'user': {
                'id': user.id,
                'username': user.username,
                'role': user.role
            }
        }), 200
    else:
        return jsonify({'success': False, 'message': 'Identifiants invalides'}), 401


@api_bp.route('/auth/logout', methods=['POST'])
@login_required
def api_logout():
    """API pour la déconnexion"""
    logout_user()
    return jsonify({'success': True, 'message': 'Déconnexion réussie'}), 200

# --- Data Endpoints ---

@api_bp.route('/produits')
def get_produits():
    """API pour obtenir la liste des produits"""
    produits = Produit.query.all()
    return jsonify([{
        'id': p.id,
        'nom': p.nom,
        'categorie': p.categorie,
        'unite': p.unite
    } for p in produits])


@api_bp.route('/marches')
def get_marches():
    """API pour obtenir la liste des marchés"""
    marches = Marche.query.all()
    return jsonify([{
        'id': m.id,
        'nom': m.nom,
        'ville': m.ville,
        'region': m.region,
        'type_marche': m.type_marche
    } for m in marches])


@api_bp.route('/prix')
def get_prix():
    """API pour obtenir les prix avec filtres"""
    produit_id = request.args.get('produit_id', type=int)
    marche_id = request.args.get('marche_id', type=int)
    date_debut = request.args.get('date_debut')
    date_fin = request.args.get('date_fin')
    
    query = PriceEntry.query.filter_by(is_validated=True)
    
    if produit_id:
        query = query.filter_by(produit_id=produit_id)
    if marche_id:
        query = query.filter_by(marche_id=marche_id)
    if date_debut:
        query = query.filter(PriceEntry.date >= datetime.strptime(date_debut, '%Y-%m-%d').date())
    if date_fin:
        query = query.filter(PriceEntry.date <= datetime.strptime(date_fin, '%Y-%m-%d').date())
    
    entries = query.order_by(PriceEntry.date.desc()).limit(100).all()
    
    return jsonify([{
        'id': e.id,
        'produit': e.produit.nom,
        'marche': e.marche.nom,
        'ville': e.marche.ville,
        'prix': e.prix,
        'unite': e.produit.unite,
        'devise': 'GNF',
        'date': e.date.isoformat(),
        'source': e.source
    } for e in entries])


@api_bp.route('/comparaison')
def get_comparaison():
    """API pour comparer les prix d'un produit entre plusieurs marchés"""
    produit_id = request.args.get('produit_id', type=int)
    marche_ids = request.args.getlist('marche_ids', type=int)
    
    if not produit_id:
        return jsonify({'error': 'produit_id est requis'}), 400
        
    comparison_data = []
    
    # Si aucun marché spécifié, prendre tous les marchés
    if not marche_ids:
        marches = Marche.query.all()
        marche_ids = [m.id for m in marches]
        
    for m_id in marche_ids:
        # Utiliser la session SQLAlchemy pour éviter l'API legacy .query.get
        from app import db
        marche = db.session.get(Marche, m_id)
        if not marche:
            continue
            
        latest_entry = PriceEntry.query.filter_by(
            produit_id=produit_id,
            marche_id=m_id,
            is_validated=True
        ).order_by(PriceEntry.date.desc()).first()
        
        if latest_entry:
            comparison_data.append({
                'marche': marche.nom,
                'marche_id': marche.id,
                'ville': marche.ville,
                'prix': latest_entry.prix,
                'unite': latest_entry.produit.unite,
                'devise': 'GNF',
                'date': latest_entry.date.isoformat()
            })
            
    return jsonify(comparison_data)


@api_bp.route('/prix/ajouter', methods=['POST'])
def ajouter_prix():
    """API pour ajouter un prix (authentification requise)

    Remarque importante :
    ---------------------
    On n'utilise pas ici le décorateur @login_required afin de garantir
    que les clients API reçoivent bien un code 401 (Unauthorized) au lieu
    d'une redirection 302 vers la page de connexion HTML. Cela simplifie
    l'utilisation de l'API (et fait passer les tests automatisés).
    """
    # Vérifier l'authentification de manière explicite pour l'API
    if not current_user.is_authenticated:
        return jsonify({'success': False, 'message': 'Authentification requise'}), 401
    data = request.get_json()
    
    try:
        prix = float(data['prix'])
        if prix <= 0:
             return jsonify({'success': False, 'message': 'Le prix doit être positif'}), 400

        entry = PriceEntry(
            produit_id=data['produit_id'],
            marche_id=data['marche_id'],
            prix=prix,
            date=datetime.strptime(data['date'], '%Y-%m-%d').date(),
            user_id=current_user.id,
            source='manual',
            notes=data.get('notes', '')
        )

        db.session.add(entry)
        db.session.commit()

        return jsonify({'success': True, 'message': 'Prix ajouté avec succès', 'id': entry.id}), 201
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400


@api_bp.route('/statistiques')
def get_statistiques():
    """API pour obtenir des statistiques générales"""
    total_produits = Produit.query.count()
    total_marches = Marche.query.count()
    total_entries = PriceEntry.query.filter_by(is_validated=True).count()
    
    # Prix moyen par produit
    prix_moyens = []
    produits = Produit.query.all()
    for produit in produits:
        entries = PriceEntry.query.filter_by(produit_id=produit.id, is_validated=True).all()
        if entries:
            prix_moyen = sum(e.prix for e in entries) / len(entries)
            prix_moyens.append({
                'produit': produit.nom,
                'prix_moyen': round(prix_moyen, 2),
                'unite': produit.unite
            })
    
    return jsonify({
        'total_produits': total_produits,
        'total_marches': total_marches,
        'total_entries': total_entries,
        'prix_moyens': prix_moyens
    })

