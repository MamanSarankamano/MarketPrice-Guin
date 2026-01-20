from flask import Blueprint, jsonify, request
from app import db
from app.models import Produit, Marche, PriceEntry
from datetime import datetime
from flask_login import login_required, current_user

api_bp = Blueprint('api', __name__)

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
        'date': e.date.isoformat(),
        'source': e.source
    } for e in entries])


@api_bp.route('/prix/ajouter', methods=['POST'])
@login_required
def ajouter_prix():
    """API pour ajouter un prix (authentification requise)"""
    data = request.get_json()
    
    try:
        entry = PriceEntry(
            produit_id=data['produit_id'],
            marche_id=data['marche_id'],
            prix=float(data['prix']),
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

