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
            username = session['user'].get('username', '')
            role = session['user'].get('role', 'user')
            id = session['user'].get('id', 0)
        return MockUser()
    
    class AnonymousUser:
        is_authenticated = False
        username = ''
        role = ''
        id = 0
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
    stats, _ = api_client.get_statistiques()
    return render_template('index.html', stats=stats)

@main_bp.route('/prix')
def prix():
    """Page des prix"""
    region = request.args.get('region', 'Kindia')
    produit_id = request.args.get('produit_id', type=int)
    
    # Récupérer les produits pour le filtre
    produits, _ = api_client.get_produits()
    
    # Récupérer les prix
    entries, _ = api_client.get_prix(produit_id=produit_id)
    
    # Filtrer par région (côté frontend car le backend filtre par marché)
    if region and entries:
        entries = [e for e in entries if e.get('ville', '').lower() == region.lower()]
    
    # Convertir les entrées en objets mock pour les templates
    class MockEntry:
        def __init__(self, data):
            self.id = data.get('id')
            self.prix = data.get('prix', 0)
            self.date_str = data.get('date', '')
            self.source = data.get('source', '')
            
            # Mock produit
            class MockProduit:
                nom = data.get('produit', '')
                unite = data.get('unite', 'kg')
                id = data.get('produit_id', 0)
            self.produit = MockProduit()
            
            # Mock marche
            class MockMarche:
                nom = data.get('marche', '')
                ville = data.get('ville', '')
                id = data.get('marche_id', 0)
            self.marche = MockMarche()
            
            # Mock date
            from datetime import datetime
            try:
                self.date = datetime.fromisoformat(self.date_str.replace('Z', '+00:00'))
            except:
                self.date = datetime.now()
    
    mock_entries = [MockEntry(e) for e in entries]
    
    # Mock produits
    class MockProduit:
        def __init__(self, data):
            self.id = data.get('id')
            self.nom = data.get('nom', '')
            self.unite = data.get('unite', 'kg')
    
    mock_produits = [MockProduit(p) for p in produits]
    
    return render_template('prix.html', 
                         entries=mock_entries, 
                         produits=mock_produits, 
                         produit_id=produit_id)

@main_bp.route('/comparaison')
def comparaison():
    """Page de comparaison"""
    produits, _ = api_client.get_produits()
    marches, _ = api_client.get_marches()
    
    # Mock objects
    class MockProduit:
        def __init__(self, data):
            self.id = data.get('id')
            self.nom = data.get('nom', '')
            self.categorie = data.get('categorie', '')
            self.unite = data.get('unite', 'kg')
    
    class MockMarche:
        def __init__(self, data):
            self.id = data.get('id')
            self.nom = data.get('nom', '')
            self.ville = data.get('ville', '')
            self.region = data.get('region', '')
    
    mock_produits = [MockProduit(p) for p in produits]
    mock_marches = [MockMarche(m) for m in marches]
    
    return render_template('comparaison.html', 
                         produits=mock_produits, 
                         marches=mock_marches)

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
    
    # Mock objects
    class MockProduit:
        def __init__(self, data):
            self.id = data.get('id')
            self.nom = data.get('nom', '')
    
    class MockMarche:
        def __init__(self, data):
            self.id = data.get('id')
            self.nom = data.get('nom', '')
            self.ville = data.get('ville', '')
    
    mock_produits = [MockProduit(p) for p in produits]
    mock_marches = [MockMarche(m) for m in marches]
    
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
        
        # Le client API retourne maintenant aussi les cookies
        result, status, cookies = api_client.login(username, password, remember)
        
        if result.get('success'):
            # Stocker les infos utilisateur
            session['user'] = result.get('user')
            session.permanent = remember
            
            # 🚨 CRITIQUE: Stocker les cookies de session du BACKEND
            # pour que l'API sache qui est cet utilisateur lors des prochaines requêtes
            session['backend_cookies'] = cookies
            
            flash(result.get('message', 'Connexion réussie'), 'success')
            
            # Rediriger vers la page demandée ou le dashboard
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
    # Appel logout au backend avec les cookies actuels
    api_client.logout()
    
    # Nettoyage complet
    session.clear()
    flash('Vous avez été déconnecté avec succès.', 'info')
    return redirect(url_for('main.index'))
