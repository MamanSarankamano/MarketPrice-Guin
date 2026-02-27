"""
Routes du serveur Flask Frontend
MarketPrice Guinée
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.api_client import api_client

# Blueprints
main_bp = Blueprint('main', __name__)
auth_bp = Blueprint('auth', __name__)

# ==================== HELPER FUNCTIONS ====================

def create_mock_user():
    """Créer un objet utilisateur mock pour les templates"""
    if 'user' in session:
        class MockUser:
            is_authenticated = True
            is_active = True
            is_anonymous = False
            username = session['user'].get('username', '')
            email = session['user'].get('email', '')
            role = session['user'].get('role', 'user')
            id = session['user'].get('id', 0)
            reputation = session['user'].get('reputation', 0)
            
            def get_id(self):
                return str(self.id)
                
            def has_role(self, role_name):
                return self.role == role_name
                
        return MockUser()
    
    class AnonymousUser:
        is_authenticated = False
        is_active = False
        is_anonymous = True
        username = ''
        email = ''
        role = ''
        id = 0
        
        def get_id(self):
            return None
            
        def has_role(self, role_name):
            return False
            
    return AnonymousUser()

# Context processor pour rendre current_user disponible dans tous les templates
@main_bp.app_context_processor
@auth_bp.app_context_processor
def inject_user():
    """Injecter current_user dans tous les templates"""
    return dict(current_user=create_mock_user())

# ==================== ROUTES PRINCIPALES ====================

@main_bp.route('/')
def index():
    """Page d'accueil"""
    # Récupérer les stats et les dernières entrées
    stats, _ = api_client.get_statistiques()
    recent_data, _ = api_client.get_prix()
    
    if not isinstance(recent_data, list):
        recent_data = []

    # Mocking for template compatibility (dot notation)
    class MockEntry:
        def __init__(self, d):
            p_data = d.get('produit', {})
            m_data = d.get('marche', {})
            self.produit = type('P', (), {
                'nom': p_data.get('nom', d.get('produit', '')), 
                'id': p_data.get('id', 0), 
                'unite': p_data.get('unite', d.get('unite', 'kg'))
            })()
            self.marche = type('M', (), {
                'nom': m_data.get('nom', d.get('marche', '')), 
                'ville': m_data.get('ville', d.get('ville', ''))
            })()
            self.prix = d.get('prix', 0)
            from datetime import datetime
            date_val = d.get('date', '')
            try:
                if isinstance(date_val, str):
                    self.date = datetime.fromisoformat(date_val.replace('Z', '+00:00'))
                else:
                    self.date = date_val
            except:
                self.date = datetime.now()

    recent_entries = [MockEntry(e) for e in recent_data[:8]]
    return render_template('index.html', recent_entries=recent_entries, **(stats or {}))

@main_bp.route('/prix')
def prix():
    """Page des prix"""
    region = request.args.get('region')
    produit_id = request.args.get('produit_id', type=int)

    # Récupérer les données
    entries, _ = api_client.get_prix(produit_id=produit_id)
    produits, _ = api_client.get_produits()
    
    # Filtrage manuel par région si nécessaire
    filtered_entries = entries if entries else []
    if region and region.lower() != 'toutes':
        # On compare avec la région du marché
        filtered_entries = [e for e in filtered_entries if e.get('marche', {}).get('region', '').lower() == region.lower()]

    class MockEntry:
        def __init__(self, data):
            self.id = data.get('id')
            self.prix = data.get('prix', 0)
            p_data = data.get('produit', {})
            m_data = data.get('marche', {})
            
            class MockProduit:
                nom = p_data.get('nom', 'Produit inconnu')
                unite = p_data.get('unite', 'unité')
                id = p_data.get('id', 0)
            self.produit = MockProduit()
            
            class MockMarche:
                nom = m_data.get('nom', 'Marché inconnu')
                ville = m_data.get('ville', '')
                region = m_data.get('region', '')
                id = m_data.get('id', 0)
            self.marche = MockMarche()
            
            from datetime import datetime
            date_val = data.get('date', '')
            try:
                if isinstance(date_val, str):
                    self.date = datetime.fromisoformat(date_val.split('T')[0])
                else:
                    self.date = date_val
            except:
                self.date = datetime.now()
    
    mock_entries = [MockEntry(e) for e in filtered_entries]
    
    # Mock produits pour les filtres
    class MockProduitObj:
        def __init__(self, d):
            self.id = d.get('id')
            self.nom = d.get('nom', '')
            self.unite = d.get('unite', 'kg')
    
    mock_produits = [MockProduitObj(p) for p in (produits if produits else [])]
    
    return render_template('prix.html', entries=mock_entries, produits=mock_produits, produit_id=produit_id)

@main_bp.route('/comparaison')
def comparaison():
    """Page de comparaison"""
    produits_raw, _ = api_client.get_produits()
    marches_raw, _ = api_client.get_marches()
    
    # Récupérer les paramètres de la requête
    produit_id = request.args.get('produit_id', type=int)
    marche_ids = request.args.getlist('marche_ids', type=int)
    
    comparison_data = []
    submitted = False
    selected_produit = None
    
    # Si un produit est sélectionné, récupérer les données de comparaison
    if produit_id:
        submitted = True
        # Fetch comparison data
        res, status = api_client.get_comparaison(produit_id, marche_ids)
        if status == 200 and isinstance(res, list):
            comparison_data = res
        
        # Trouver le produit sélectionné pour l'affichage (image, nom)
        if produits_raw:
            selected_produit = next((p for p in produits_raw if p.get('id') == produit_id), None)
    
    class MockProduit:
        def __init__(self, d):
            if d:
                self.id = d.get('id')
                self.nom = d.get('nom', '')
                self.categorie = d.get('categorie', '')
                self.unite = d.get('unite', 'kg')
            else:
                self.id = None
                self.nom = ''
                self.categorie = ''
                self.unite = 'kg'
    
    class MockMarche:
        def __init__(self, d):
            self.id = d.get('id')
            self.nom = d.get('nom', '')
            self.ville = d.get('ville', '')
            self.region = d.get('region', '')
            
    class MockComparisonEntry:
        def __init__(self, d):
            # Aplatir la structure pour le template
            marche_data = d.get('marche', {})
            self.marche = marche_data.get('nom', 'Inconnu')
            self.ville = marche_data.get('ville', '')
            self.prix = d.get('prix', 0)
            
            from datetime import datetime
            date_val = d.get('date', '')
            try:
                if isinstance(date_val, str):
                    self.date = datetime.fromisoformat(date_val.split('T')[0])
                else:
                    self.date = date_val
            except:
                self.date = datetime.now()
    
    mock_produits = [MockProduit(p) for p in (produits_raw if produits_raw else [])]
    mock_marches = [MockMarche(m) for m in (marches_raw if marches_raw else [])]
    
    processed_comparison_data = []
    if comparison_data:
        processed_comparison_data = [MockComparisonEntry(d) for d in comparison_data]
    
    current_produit_obj = MockProduit(selected_produit) if selected_produit else None
    
    return render_template('comparaison.html', 
                           produits=mock_produits, 
                           marches=mock_marches,
                           comparison_data=processed_comparison_data,
                           submitted=submitted,
                           produit_id=produit_id,
                           marche_ids=marche_ids,
                           produit=current_produit_obj)

@main_bp.route('/about')
def about():
    """Page à propos"""
    return render_template('about.html')

@main_bp.route('/contact')
def contact():
    """Page contact"""
    return render_template('contact.html')

@main_bp.route('/dashboard')
def dashboard():
    """Tableau de bord utilisateur"""
    if 'user' not in session:
        flash('Vous devez être connecté pour accéder à cette page.', 'warning')
        return redirect(url_for('auth.login', next=request.url))
    
    return render_template('dashboard.html')

@main_bp.route('/saisie')
def saisie():
    """Page de saisie de prix"""
    if 'user' not in session:
        flash('Vous devez être connecté pour saisir un prix.', 'warning')
        return redirect(url_for('auth.login', next=request.url))
    
    produits, _ = api_client.get_produits()
    marches, _ = api_client.get_marches()
    
    class MockProduit:
        def __init__(self, d):
            self.id = d.get('id')
            self.nom = d.get('nom', '')
    
    class MockMarche:
        def __init__(self, d):
            self.id = d.get('id')
            self.nom = d.get('nom', '')
            self.ville = d.get('ville', '')
    
    mock_produits = [MockProduit(p) for p in (produits if produits else [])]
    mock_marches = [MockMarche(m) for m in (marches if marches else [])]
    
    return render_template('saisie.html', produits=mock_produits, marches=mock_marches)

@main_bp.route('/rapports')
def rapports():
    """Page de rapports"""
    if 'user' not in session:
        flash('Vous devez être connecté pour accéder aux rapports.', 'warning')
        return redirect(url_for('auth.login', next=request.url))
    
    return render_template('rapports.html')

@main_bp.route('/prediction')
def prediction():
    """Page de prédiction"""
    return render_template('prediction.html')

@main_bp.route('/graphique')
def graphique():
    """Page de graphique"""
    return render_template('graphique.html')

@main_bp.route('/admin')
def admin_dashboard():
    """Tableau de bord admin"""
    if 'user' not in session or session['user'].get('role') != 'admin':
        flash('Accès non autorisé.', 'danger')
        return redirect(url_for('main.index'))
    
    return render_template('admin.html')

@main_bp.route('/dashboard_pro')
def dashboard_pro():
    """Tableau de bord professionnel"""
    if 'user' not in session:
        flash('Vous devez être connecté pour accéder à cette page.', 'warning')
        return redirect(url_for('auth.login', next=request.url))
    
    return render_template('dashboard_pro.html')

# ==================== ROUTES AUTHENTIFICATION ====================

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Page de connexion"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = request.form.get('remember') == 'on'
        
        result, status, cookies = api_client.login(username, password, remember)
        
        if result.get('success'):
            session['user'] = result.get('user')
            session.permanent = remember
            session['backend_cookies'] = cookies
            flash(result.get('message', 'Connexion réussie'), 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('main.dashboard'))
        else:
            flash(result.get('message', 'Erreur de connexion'), 'danger')
    
    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Page d'inscription"""
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        password_confirm = request.form.get('password_confirm')
        role = request.form.get('role', 'user')
        
        result, status = api_client.register(username, email, password, password_confirm, role)
        
        if result.get('success'):
            flash(result.get('message', 'Inscription réussie'), 'success')
            return redirect(url_for('auth.login'))
        else:
            flash(result.get('message', 'Erreur lors de l\'inscription'), 'danger')
    
    return render_template('auth/register.html')

@auth_bp.route('/logout')
def logout():
    """Déconnexion"""
    api_client.logout()
    session.clear()
    flash('Vous avez été déconnecté avec succès.', 'info')
    return redirect(url_for('main.index'))
