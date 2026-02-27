from flask import Blueprint, jsonify, request
from app import db, cache
from app.models import Produit, Marche, PriceEntry, User
from datetime import datetime
from flask_login import login_required, current_user
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload
from sqlalchemy import func, text
from app import limiter

api_bp = Blueprint('api', __name__)

# Liste blanche des rôles autorisés à l'inscription
ALLOWED_ROLES = {'user', 'contributor', 'commercant', 'ong'}

# Note : Les endpoints d'authentification sont dans auth.py (/auth/*)
# Pas de duplication ici.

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
@limiter.limit("200 per minute")
@cache.cached(timeout=60, query_string=True)
def get_prix():
    """API pour obtenir les prix avec filtres"""
    produit_id = request.args.get('produit_id', type=int)
    marche_id = request.args.get('marche_id', type=int)
    date_debut = request.args.get('date_debut')
    date_fin = request.args.get('date_fin')
    # Pagination parameters
    page = max(1, request.args.get('page', 1, type=int))
    per_page = min(request.args.get('per_page', 100, type=int), 500)

    # On désactive temporairement le filtre de validation pour que l'utilisateur 
    # voie ses produits immédiatement après la saisie
    query = PriceEntry.query.options(selectinload(PriceEntry.produit), selectinload(PriceEntry.marche))

    if produit_id:
        query = query.filter_by(produit_id=produit_id)
    if marche_id:
        query = query.filter_by(marche_id=marche_id)
    if date_debut:
        try:
            query = query.filter(PriceEntry.date >= datetime.strptime(date_debut, '%Y-%m-%d').date())
        except ValueError:
            return jsonify({'error': 'date_debut format attendu: YYYY-MM-DD'}), 400
    if date_fin:
        try:
            query = query.filter(PriceEntry.date <= datetime.strptime(date_fin, '%Y-%m-%d').date())
        except ValueError:
            return jsonify({'error': 'date_fin format attendu: YYYY-MM-DD'}), 400

    entries = query.order_by(PriceEntry.date.desc()).offset((page - 1) * per_page).limit(per_page).all()

    return jsonify([{
        'id': e.id,
        'produit': {
            'id': e.produit.id if e.produit else None,
            'nom': e.produit.nom if e.produit else None,
            'unite': e.produit.unite if e.produit else None
        },
        'marche': {
            'id': e.marche.id if e.marche else None,
            'nom': e.marche.nom if e.marche else None,
            'ville': e.marche.ville if e.marche else None,
            'region': e.marche.region if e.marche else None
        },
        'prix': e.prix,
        'devise': 'GNF',
        'date': e.date.isoformat(),
        'source': e.source
    } for e in entries])



@api_bp.route('/comparaison')
@limiter.limit("200 per minute")
@cache.cached(timeout=60, query_string=True)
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

    # Use a single SQL query with a window function to pick the latest row per market.
    # This reduces roundtrips and should be faster under concurrency.
    if not marche_ids:
        return jsonify(comparison_data)

    # Build named placeholders for safe binding
    placeholders = ','.join(f':m{i}' for i in range(len(marche_ids)))
    sql = f"""
    SELECT pe.id, pe.produit_id, pe.marche_id, pe.prix, pe.date,
           m.nom AS marche_nom, m.ville AS marche_ville, p.nom AS produit_nom, p.unite AS produit_unite
    FROM (
      SELECT *, ROW_NUMBER() OVER (PARTITION BY marche_id ORDER BY date DESC) AS rn
      FROM price_entries
      WHERE produit_id = :produit_id AND is_validated = 1 AND marche_id IN ({placeholders})
    ) AS pe
    LEFT JOIN marches m ON m.id = pe.marche_id
    LEFT JOIN produits p ON p.id = pe.produit_id
    WHERE pe.rn = 1
    """

    params = {'produit_id': produit_id}
    for i, mid in enumerate(marche_ids):
        params[f'm{i}'] = mid

    try:
        res = db.session.execute(text(sql), params)
        rows = res.fetchall()
        for r in rows:
            comparison_data.append({
                'marche': {
                    'id': r.marche_id,
                    'nom': r.marche_nom,
                    'ville': r.marche_ville
                },
                'produit': {
                    'id': r.produit_id,
                    'nom': r.produit_nom,
                    'unite': r.produit_unite
                },
                'prix': r.prix,
                'devise': 'GNF',
                'date': getattr(r.date, 'isoformat', lambda: r.date)()
            })
    except (KeyError, TypeError) as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': 'Erreur de données dans la réponse'}), 500
    except Exception:
        import traceback
        traceback.print_exc()
        return jsonify({'error': 'Erreur interne lors de la récupération des données'}), 500

    return jsonify(comparison_data)


@api_bp.route('/prix/ajouter', methods=['POST'])
@login_required
def ajouter_prix():
    """API pour ajouter un prix (authentification requise via @login_required)"""
    data = request.get_json(silent=True)
    if not data:
        return jsonify({'success': False, 'message': 'Corps de requête JSON requis'}), 400

    # Validation des champs obligatoires
    required_fields = ['produit_id', 'marche_id', 'prix', 'date']
    missing = [f for f in required_fields if f not in data]
    if missing:
        return jsonify({'success': False, 'message': f'Champs manquants : {', '.join(missing)}'}), 400

    try:
        prix = float(data['prix'])
    except (ValueError, TypeError):
        return jsonify({'success': False, 'message': 'Le prix doit être un nombre'}), 400

    if prix <= 0:
        return jsonify({'success': False, 'message': 'Le prix doit être positif'}), 400

    try:
        date_parsed = datetime.strptime(data['date'], '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'success': False, 'message': 'Format de date attendu : YYYY-MM-DD'}), 400

    try:
        entry = PriceEntry(
            produit_id=data['produit_id'],
            marche_id=data['marche_id'],
            prix=prix,
            date=date_parsed,
            user_id=current_user.id,
            source='manual',
            notes=data.get('notes', '')
        )
        db.session.add(entry)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Prix ajouté avec succès', 'id': entry.id}), 201
    except IntegrityError:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'Produit ou marché invalide'}), 400
    except Exception:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'Erreur lors de l\'enregistrement'}), 500


@api_bp.route('/statistiques')
@cache.cached(timeout=60)
def get_statistiques():
    """API pour obtenir des statistiques générales"""
    total_produits = Produit.query.count()
    total_marches = Marche.query.count()
    total_entries = PriceEntry.query.filter_by(is_validated=True).count()
    
    # Prix moyen par produit (OPTIMISÉ)
    results = db.session.query(
        Produit.nom,
        Produit.unite,
        func.avg(PriceEntry.prix).label('prix_moyen')
    ).join(PriceEntry).filter(
        PriceEntry.is_validated == True
    ).group_by(Produit.id, Produit.nom, Produit.unite).all()

    prix_moyens = [{
        'produit': r.nom,
        'prix_moyen': round(r.prix_moyen, 2),
        'unite': r.unite
    } for r in results]
    
    return jsonify({
        'total_produits': total_produits,
        'total_marches': total_marches,
        'total_entries': total_entries,
        'prix_moyens': prix_moyens
    })


# --- Endpoints migrés de routes.py (JSON uniquement) ---

@api_bp.route('/predictions')
@limiter.limit("100 per minute")
def get_predictions_api():
    """API pour obtenir les prédictions de prix"""
    from app.prediction import get_predictions

    produit_id = request.args.get('produit_id', type=int)
    marche_id = request.args.get('marche_id', type=int)
    jours = request.args.get('jours', type=int, default=7)

    if not produit_id:
        return jsonify({'error': 'produit_id est requis'}), 400

    result, error = get_predictions(produit_id, marche_id, jours)
    if error:
        return jsonify({'error': error}), 404

    # Serialiser les dates dans les prédictions
    serialized_predictions = []
    for p in result.get('predictions', []):
        serialized_predictions.append({
            'date': p['date'].isoformat() if hasattr(p['date'], 'isoformat') else str(p['date']),
            'prix_pred': p['prix_pred'],
            'jour_semaine': p['jour_semaine']
        })

    return jsonify({
        'predictions': serialized_predictions,
        'tendance': result.get('tendance'),
        'derniere_date': result.get('derniere_date')
    })


@api_bp.route('/dashboard')
def get_dashboard():
    """API pour obtenir les données du tableau de bord"""
    from sqlalchemy.orm import selectinload

    total_produits = Produit.query.count()
    total_marches = Marche.query.count()
    total_entries = PriceEntry.query.count()

    # Dernières entrées de prix
    recent_entries = PriceEntry.query.options(
        selectinload(PriceEntry.produit),
        selectinload(PriceEntry.marche)
    ).order_by(PriceEntry.date.desc(), PriceEntry.created_at.desc()).limit(10).all()

    entries_data = [{
        'id': e.id,
        'produit': {
            'id': e.produit.id if e.produit else None,
            'nom': e.produit.nom if e.produit else None,
            'unite': e.produit.unite if e.produit else None
        },
        'marche': {
            'id': e.marche.id if e.marche else None,
            'nom': e.marche.nom if e.marche else None,
            'ville': e.marche.ville if e.marche else None
        },
        'prix': e.prix,
        'date': e.date.isoformat() if e.date else None,
        'source': e.source
    } for e in recent_entries]

    return jsonify({
        'total_produits': total_produits,
        'total_marches': total_marches,
        'total_entries': total_entries,
        'recent_entries': entries_data
    })


@api_bp.route('/rapports/generer', methods=['POST'])
def generer_rapport():
    """API pour générer un rapport Excel — retourne le fichier directement"""
    from flask import send_file
    from sqlalchemy.orm import selectinload
    import pandas as pd
    import io

    # Vérifier l'authentification
    from flask_login import current_user
    if not current_user.is_authenticated:
        return jsonify({'success': False, 'message': 'Authentification requise'}), 401

    data = request.get_json(silent=True) or {}
    produit_id = data.get('produit_id')
    marche_id = data.get('marche_id')
    date_debut = data.get('date_debut')
    date_fin = data.get('date_fin')

    # Construire la requête
    query = PriceEntry.query.options(
        selectinload(PriceEntry.produit),
        selectinload(PriceEntry.marche)
    ).filter_by(is_validated=True)

    if produit_id:
        query = query.filter_by(produit_id=produit_id)
    if marche_id:
        query = query.filter_by(marche_id=marche_id)
    if date_debut:
        try:
            query = query.filter(PriceEntry.date >= datetime.strptime(date_debut, '%Y-%m-%d').date())
        except ValueError:
            return jsonify({'error': 'date_debut format attendu: YYYY-MM-DD'}), 400
    if date_fin:
        try:
            query = query.filter(PriceEntry.date <= datetime.strptime(date_fin, '%Y-%m-%d').date())
        except ValueError:
            return jsonify({'error': 'date_fin format attendu: YYYY-MM-DD'}), 400

    entries = query.order_by(PriceEntry.date).all()

    if not entries:
        return jsonify({'error': 'Aucune donnée correspondant aux critères'}), 404

    # Créer un DataFrame pandas
    rows = []
    for entry in entries:
        rows.append({
            'Date': entry.date.isoformat() if entry.date else '',
            'Produit': entry.produit.nom if entry.produit else '',
            'Marché': entry.marche.nom if entry.marche else '',
            'Ville': entry.marche.ville if entry.marche else '',
            'Région': entry.marche.region if entry.marche else '',
            f'Prix (GNF)': entry.prix,
            'Source': entry.source
        })

    df = pd.DataFrame(rows)

    # Générer Excel
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Rapport Prix')
    output.seek(0)

    return send_file(output,
                    mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                    as_attachment=True,
                    download_name=f'rapport_prix_{datetime.now().strftime("%Y%m%d")}.xlsx')


@api_bp.route('/graphique')
@limiter.limit("200 per minute")
@cache.cached(timeout=60, query_string=True)
def get_graphique():
    """API pour obtenir les données pour un graphique d'évolution des prix"""
    from sqlalchemy.orm import selectinload

    produit_id = request.args.get('produit_id', type=int)
    marche_id = request.args.get('marche_id', type=int)

    if not produit_id:
        return jsonify({'error': 'produit_id est requis'}), 400

    query = PriceEntry.query.filter_by(produit_id=produit_id, is_validated=True)
    if marche_id:
        query = query.filter_by(marche_id=marche_id)

    entries = query.options(
        selectinload(PriceEntry.marche),
        selectinload(PriceEntry.produit)
    ).order_by(PriceEntry.date).all()

    if not entries:
        return jsonify({'error': 'Aucune donnée trouvée'}), 404

    # Grouper par marché
    series = {}
    for e in entries:
        marche_nom = e.marche.nom if e.marche else 'Inconnu'
        if marche_nom not in series:
            series[marche_nom] = []
        series[marche_nom].append({
            'date': e.date.isoformat() if e.date else None,
            'prix': e.prix
        })

    return jsonify({
        'produit': entries[0].produit.nom if entries[0].produit else None,
        'unite': entries[0].produit.unite if entries[0].produit else None,
        'series': series
    })


@api_bp.route('/chat', methods=['POST'])
@limiter.limit("30 per minute")
def chat():
    """API pour le widget de chat - Assistant MarketPrice"""
    data = request.get_json(silent=True)
    if not data or 'message' not in data:
        return jsonify({'error': 'Message requis'}), 400
    
    user_message = data['message'].lower()
    
    # Réponses basées sur des mots-clés
    if 'prix' in user_message or 'coût' in user_message or 'combien' in user_message:
        response = "Pour consulter les prix actuels, rendez-vous sur la page 'Prix du Marché'. Vous pouvez filtrer par produit et par région."
    
    elif 'riz' in user_message:
        # Réponse avec données réelles
        try:
            riz = Produit.query.filter(Produit.nom.ilike('%riz%')).first()
            if riz:
                latest = PriceEntry.query.filter_by(produit_id=riz.id, is_validated=True).order_by(PriceEntry.date.desc()).first()
                if latest:
                    response = f"Le dernier prix enregistré pour le {riz.nom} est de {latest.prix:,.0f} GNF/{riz.unite} au marché {latest.marche.nom} le {latest.date.strftime('%d/%m/%Y')}."
                else:
                    response = f"Nous avons le produit '{riz.nom}' dans notre base, mais aucun prix récent n'est disponible."
            else:
                response = "Désolé, je n'ai pas trouvé d'information sur le riz dans notre base de données."
        except Exception:
            response = "Désolé, une erreur s'est produite lors de la recherche."
    
    elif 'huile' in user_message:
        try:
            huile = Produit.query.filter(Produit.nom.ilike('%huile%')).first()
            if huile:
                latest = PriceEntry.query.filter_by(produit_id=huile.id, is_validated=True).order_by(PriceEntry.date.desc()).first()
                if latest:
                    response = f"Le dernier prix enregistré pour {huile.nom} est de {latest.prix:,.0f} GNF/{huile.unite} au marché {latest.marche.nom}."
                else:
                    response = f"Nous avons le produit '{huile.nom}' dans notre base, mais aucun prix récent n'est disponible."
            else:
                response = "Désolé, je n'ai pas trouvé d'information sur l'huile dans notre base de données."
        except Exception:
            response = "Désolé, une erreur s'est produite lors de la recherche."
    
    elif 'marché' in user_message or 'marche' in user_message:
        response = "Nous couvrons plusieurs marchés en Guinée : Madina, Niger, Cosa (Conakry), Km36 (Kindia), et d'autres. Utilisez la page 'Comparateur' pour comparer les prix entre différents marchés."
    
    elif 'comparaison' in user_message or 'comparer' in user_message:
        response = "Notre page 'Comparateur' vous permet de comparer les prix d'un même produit entre différents marchés. C'est très utile pour trouver les meilleurs prix !"
    
    elif 'aide' in user_message or 'help' in user_message:
        response = "Je peux vous aider à trouver des informations sur les prix des produits alimentaires en Guinée. Posez-moi une question sur un produit spécifique (riz, huile, oignon, etc.) ou consultez nos pages Prix et Comparateur."
    
    elif 'bonjour' in user_message or 'salut' in user_message or 'hello' in user_message:
        response = "Bonjour ! Je suis l'assistant MarketPrice. Comment puis-je vous aider aujourd'hui ? Vous pouvez me poser des questions sur les prix des produits alimentaires en Guinée."
    
    elif 'merci' in user_message or 'thank' in user_message:
        response = "De rien ! N'hésitez pas si vous avez d'autres questions sur les prix des produits."
    
    else:
        response = "Je suis l'assistant MarketPrice. Posez-moi une question sur les prix des produits alimentaires en Guinée ! Par exemple : 'Quel est le prix du riz ?' ou 'Comment comparer les prix ?'"
    
    return jsonify({'response': response})
