from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for, send_file
from flask_login import login_required, current_user
from app import db
from app.models import Produit, Marche, PriceEntry, PriceAlert, User
from app.prediction import get_predictions
from datetime import datetime, timedelta
import pandas as pd
import plotly.graph_objs as go
import plotly.utils
import json
import io

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Page d'accueil"""
    # Statistiques générales
    total_produits = Produit.query.count()
    total_marches = Marche.query.count()
    total_entries = PriceEntry.query.count()
    
    # Dernières entrées de prix
    recent_entries = PriceEntry.query.order_by(PriceEntry.created_at.desc()).limit(10).all()
    
    return render_template('index.html',
                         total_produits=total_produits,
                         total_marches=total_marches,
                         total_entries=total_entries,
                         recent_entries=recent_entries)


@main_bp.route('/dashboard')
@login_required
def dashboard():
    """Tableau de bord utilisateur"""
    # Redirection basée sur le rôle
    if current_user.role in ['commercant', 'ong']:
        return render_template('dashboard_pro.html')
    elif current_user.role == 'admin':
        return redirect(url_for('main.admin_dashboard'))
    
    # Dashboard Standard (Visiteur/Contributeur)
    # Produits suivis par l'utilisateur (à implémenter via favoris, pour l'instant tous)
    produits = Produit.query.limit(5).all()
    # Vos contributions récentes
    my_entries = PriceEntry.query.filter_by(user_id=current_user.id).order_by(PriceEntry.created_at.desc()).limit(10).all()
    
    return render_template('dashboard.html', produits=produits, my_entries=my_entries)


@main_bp.route('/admin')
@login_required
def admin_dashboard():
    """Tableau de bord administrateur"""
    if current_user.role != 'admin':
        flash('Accès non autorisé.', 'error')
        return redirect(url_for('main.index'))
        
    total_users = User.query.count()
    pending_entries = PriceEntry.query.filter_by(is_validated=False).count()
    total_products = Produit.query.count()
    total_markets = Marche.query.count()
    
    return render_template('admin.html', 
                         total_users=total_users,
                         pending_entries=pending_entries,
                         total_products=total_products,
                         total_markets=total_markets)


@main_bp.route('/prix')
def prix():
    """Page de visualisation des prix"""
    produits = Produit.query.all()
    marches = Marche.query.all()
    
    # Paramètres de filtrage
    produit_id = request.args.get('produit_id', type=int)
    marche_id = request.args.get('marche_id', type=int)
    date_debut = request.args.get('date_debut')
    date_fin = request.args.get('date_fin')
    
    # Requête de base
    query = PriceEntry.query.filter_by(is_validated=True)
    
    if produit_id:
        query = query.filter_by(produit_id=produit_id)
    if marche_id:
        query = query.filter_by(marche_id=marche_id)
    if date_debut:
        query = query.filter(PriceEntry.date >= datetime.strptime(date_debut, '%Y-%m-%d').date())
    if date_fin:
        query = query.filter(PriceEntry.date <= datetime.strptime(date_fin, '%Y-%m-%d').date())
    
    entries = query.order_by(PriceEntry.date.desc()).all()
    
    return render_template('prix.html', 
                         produits=produits, 
                         marches=marches,
                         entries=entries,
                         produit_id=produit_id,
                         marche_id=marche_id)


@main_bp.route('/graphique')
def graphique():
    """Page de graphiques d'évolution des prix"""
    produits = Produit.query.all()
    marches = Marche.query.all()
    
    produit_id = request.args.get('produit_id', type=int)
    marche_id = request.args.get('marche_id', type=int)
    
    graph_json = None
    
    if produit_id:
        query = PriceEntry.query.filter_by(produit_id=produit_id, is_validated=True)
        if marche_id:
            query = query.filter_by(marche_id=marche_id)
        
        entries = query.order_by(PriceEntry.date).all()
        
        if entries:
            dates = [entry.date for entry in entries]
            prix = [entry.prix for entry in entries]
            marches_noms = [entry.marche.nom for entry in entries]
            
            # Créer le graphique avec Plotly
            fig = go.Figure()
            
            # Grouper par marché si plusieurs marchés
            if marche_id:
                fig.add_trace(go.Scatter(
                    x=dates,
                    y=prix,
                    mode='lines+markers',
                    name=entries[0].marche.nom,
                    line=dict(color='#2E86AB', width=2)
                ))
            else:
                # Un graphique par marché
                marches_unique = list(set(marches_noms))
                colors = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D', '#6A994E']
                
                for i, marche_nom in enumerate(marches_unique):
                    marche_entries = [e for e in entries if e.marche.nom == marche_nom]
                    if marche_entries:
                        fig.add_trace(go.Scatter(
                            x=[e.date for e in marche_entries],
                            y=[e.prix for e in marche_entries],
                            mode='lines+markers',
                            name=marche_nom,
                            line=dict(color=colors[i % len(colors)], width=2)
                        ))
            
            fig.update_layout(
                title=f'Évolution des prix - {entries[0].produit.nom}',
                xaxis_title='Date',
                yaxis_title=f'Prix (GNF / {entries[0].produit.unite})',
                hovermode='x unified',
                template='plotly_white'
            )
            
            graph_json = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
    
    return render_template('graphique.html',
                         produits=produits,
                         marches=marches,
                         produit_id=produit_id,
                         marche_id=marche_id,
                         graph_json=graph_json)


@main_bp.route('/comparaison')
def comparaison():
    """Page de comparaison des prix entre marchés"""
    produits = Produit.query.all()
    marches = Marche.query.all()
    
    produit_id = request.args.get('produit_id', type=int)
    marche_ids = request.args.getlist('marche_ids', type=int)
    
    comparison_data = []
    
    if produit_id and marche_ids:
        from app import db
        for marche_id in marche_ids:
            # Utiliser la session SQLAlchemy pour éviter l'API legacy .query.get
            marche = db.session.get(Marche, marche_id)
            latest_entry = PriceEntry.query.filter_by(
                produit_id=produit_id,
                marche_id=marche_id,
                is_validated=True
            ).order_by(PriceEntry.date.desc()).first()
            
            if latest_entry:
                comparison_data.append({
                    'marche': marche.nom,
                    'prix': latest_entry.prix,
                    'date': latest_entry.date,
                    'ville': marche.ville
                })
    
    return render_template('comparaison.html',
                         produits=produits,
                         marches=marches,
                         produit_id=produit_id,
                         marche_ids=marche_ids,
                         comparison_data=comparison_data)


@main_bp.route('/saisie', methods=['GET', 'POST'])
@login_required
def saisie():
    """Page de saisie manuelle des prix"""
    if request.method == 'POST':
        produit_id = request.form.get('produit_id', type=int)
        marche_id = request.form.get('marche_id', type=int)
        prix = request.form.get('prix', type=float)
        date = request.form.get('date')
        notes = request.form.get('notes', '')
        
        if produit_id and marche_id and prix and date:
            entry = PriceEntry(
                produit_id=produit_id,
                marche_id=marche_id,
                prix=prix,
                date=datetime.strptime(date, '%Y-%m-%d').date(),
                user_id=current_user.id,
                source='manual',
                notes=notes
            )
            db.session.add(entry)
            db.session.commit()
            flash('Prix enregistré avec succès !', 'success')
            return redirect(url_for('main.saisie'))
        else:
            flash('Veuillez remplir tous les champs obligatoires.', 'error')
    
    produits = Produit.query.all()
    marches = Marche.query.all()
    today = datetime.now().date().isoformat()
    return render_template('saisie.html', produits=produits, marches=marches, today=today)


@main_bp.route('/prediction')
def prediction():
    """Page de prédiction des prix"""
    produits = Produit.query.all()
    marches = Marche.query.all()
    
    produit_id = request.args.get('produit_id', type=int)
    marche_id = request.args.get('marche_id', type=int)
    jours = request.args.get('jours', type=int, default=7)
    
    predictions_data = None
    error_message = None
    
    if produit_id:
        result, error = get_predictions(produit_id, marche_id, jours)
        if error:
            error_message = error
        else:
            predictions_data = result
    
    return render_template('prediction.html',
                         produits=produits,
                         marches=marches,
                         produit_id=produit_id,
                         marche_id=marche_id,
                         jours=jours,
                         predictions_data=predictions_data,
                         error_message=error_message)


@main_bp.route('/rapports')
@login_required
def rapports():
    """Page de génération de rapports"""
    produits = Produit.query.all()
    marches = Marche.query.all()
    
    return render_template('rapports.html', produits=produits, marches=marches)


@main_bp.route('/rapports/generer', methods=['POST'])
@login_required
def generer_rapport():
    """Générer un rapport Excel"""
    produit_id = request.form.get('produit_id', type=int)
    marche_id = request.form.get('marche_id', type=int)
    date_debut = request.form.get('date_debut')
    date_fin = request.form.get('date_fin')
    format_rapport = request.form.get('format', 'excel')
    
    # Construire la requête
    query = PriceEntry.query.filter_by(is_validated=True)
    
    if produit_id:
        query = query.filter_by(produit_id=produit_id)
    if marche_id:
        query = query.filter_by(marche_id=marche_id)
    if date_debut:
        query = query.filter(PriceEntry.date >= datetime.strptime(date_debut, '%Y-%m-%d').date())
    if date_fin:
        query = query.filter(PriceEntry.date <= datetime.strptime(date_fin, '%Y-%m-%d').date())
    
    entries = query.order_by(PriceEntry.date).all()
    
    # Créer un DataFrame pandas
    data = []
    for entry in entries:
        data.append({
            'Date': entry.date,
            'Produit': entry.produit.nom,
            'Marché': entry.marche.nom,
            'Ville': entry.marche.ville,
            'Région': entry.marche.region,
            f'Prix (GNF/{entry.produit.unite})': entry.prix,
            'Source': entry.source
        })
    
    df = pd.DataFrame(data)
    
    if format_rapport == 'excel':
        # Générer Excel
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Rapport Prix')
        output.seek(0)
        
        return send_file(output, 
                        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                        as_attachment=True,
                        download_name=f'rapport_prix_{datetime.now().strftime("%Y%m%d")}.xlsx')
    
    flash('Format de rapport non supporté.', 'error')
    return redirect(url_for('main.rapports'))


@main_bp.route('/about')
def about():
    """Page À Propos"""
    return render_template('about.html')


@main_bp.route('/contact')
def contact():
    """Page Contact"""
    return render_template('contact.html')

