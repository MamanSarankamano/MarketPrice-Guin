# 🔧 GUIDE D'INTÉGRATION : Frontend ↔️ Backend

## 🎯 OBJECTIF
Connecter le frontend (templates HTML) au backend (API JSON) de manière fonctionnelle.

---

## 📋 SOLUTION 1 : AJAX + Formulaires (Rapide)

### Principe
Intercepter les soumissions de formulaires avec JavaScript, envoyer des requêtes JSON au backend, puis gérer les réponses.

### 1️⃣ Modifier le formulaire de connexion

**Fichier:** `frontend/MarketPrice-Guin-e/app/templates/auth/login.html`

**Remplacer le formulaire par:**

```html
{% extends 'base.html' %}

{% block title %}Connexion - MarketPrice{% endblock %}

{% block content %}
<div class="row justify-content-center align-items-center" style="min-height: 70vh;">
    <div class="col-md-6 col-lg-5">
        <div class="text-center mb-4">
            <a href="{{ url_for('main.index') }}" class="d-inline-block mb-3">
                <img src="{{ url_for('static', filename='img/logo_final.png') }}" alt="Logo" class="logo-img"
                    style="height: 100px;">
            </a>
            <h2 class="fw-bold text-dark">Bon retour !</h2>
            <p class="text-muted">Connectez-vous pour accéder à votre espace.</p>
        </div>

        <!-- Alert pour les messages -->
        <div id="login-alert" class="alert alert-dismissible fade d-none" role="alert">
            <div id="login-message"></div>
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>

        <div class="card border-0 shadow-lg">
            <div class="card-body p-4 p-md-5">
                <form id="login-form">
                    <div class="mb-3">
                        <label class="form-label fw-bold small text-uppercase">Nom d'utilisateur</label>
                        <div class="input-group">
                            <span class="input-group-text bg-light border-end-0"><i
                                    class="bi bi-person text-muted"></i></span>
                            <input type="text" name="username" id="username" class="form-control border-start-0 ps-0"
                                placeholder="Entrez votre pseudo" required autofocus>
                        </div>
                    </div>

                    <div class="mb-3">
                        <label class="form-label fw-bold small text-uppercase d-flex justify-content-between">
                            Mot de passe
                            <a href="#" class="text-decoration-none small">Oublié ?</a>
                        </label>
                        <div class="input-group">
                            <span class="input-group-text bg-light border-end-0"><i
                                    class="bi bi-lock text-muted"></i></span>
                            <input type="password" name="password" id="password" class="form-control border-start-0 ps-0"
                                placeholder="••••••••" required>
                        </div>
                    </div>

                    <div class="mb-4 form-check">
                        <input type="checkbox" name="remember" id="remember" class="form-check-input">
                        <label class="form-check-label small" for="remember">Se souvenir de moi</label>
                    </div>

                    <button type="submit" id="login-btn" class="btn btn-secondary w-100 fw-bold py-2 mb-3 shadow-sm rounded-pill">
                        <span id="login-btn-text">Se connecter</span>
                        <span id="login-spinner" class="spinner-border spinner-border-sm d-none" role="status"></span>
                    </button>

                    <p class="text-center mb-0 small text-muted">
                        Pas encore de compte ? <a href="{{ url_for('auth.register') }}" class="fw-bold">S'inscrire
                            gratuitement</a>
                    </p>
                </form>
            </div>
        </div>
    </div>
</div>

<script>
document.getElementById('login-form').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const btn = document.getElementById('login-btn');
    const btnText = document.getElementById('login-btn-text');
    const spinner = document.getElementById('login-spinner');
    const alert = document.getElementById('login-alert');
    const message = document.getElementById('login-message');
    
    // Désactiver le bouton
    btn.disabled = true;
    btnText.classList.add('d-none');
    spinner.classList.remove('d-none');
    
    // Récupérer les données
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    const remember = document.getElementById('remember').checked;
    
    try {
        const response = await fetch('http://localhost:5000/auth/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include', // Important pour les cookies de session
            body: JSON.stringify({
                username: username,
                password: password,
                remember: remember
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Succès
            alert.className = 'alert alert-success alert-dismissible fade show';
            message.textContent = data.message;
            
            // Rediriger après 1 seconde
            setTimeout(() => {
                window.location.href = '{{ url_for("main.dashboard") }}';
            }, 1000);
        } else {
            // Erreur
            alert.className = 'alert alert-danger alert-dismissible fade show';
            message.textContent = data.message;
            
            // Réactiver le bouton
            btn.disabled = false;
            btnText.classList.remove('d-none');
            spinner.classList.add('d-none');
        }
    } catch (error) {
        console.error('Erreur:', error);
        alert.className = 'alert alert-danger alert-dismissible fade show';
        message.textContent = 'Erreur de connexion au serveur. Vérifiez que le backend est démarré.';
        
        // Réactiver le bouton
        btn.disabled = false;
        btnText.classList.remove('d-none');
        spinner.classList.add('d-none');
    }
});
</script>
{% endblock %}
```

---

### 2️⃣ Modifier le formulaire d'inscription

**Fichier:** `frontend/MarketPrice-Guin-e/app/templates/auth/register.html`

**Ajouter ce script à la fin du fichier (avant `{% endblock %}`):**

```html
{% block extra_js %}
<script>
document.querySelector('form').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const formData = new FormData(this);
    const data = {
        username: formData.get('username'),
        email: formData.get('email'),
        password: formData.get('password'),
        password_confirm: formData.get('password_confirm'),
        role: formData.get('role')
    };
    
    try {
        const response = await fetch('http://localhost:5000/auth/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include',
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (result.success) {
            alert('✅ ' + result.message);
            window.location.href = '{{ url_for("auth.login") }}';
        } else {
            alert('❌ ' + result.message);
        }
    } catch (error) {
        console.error('Erreur:', error);
        alert('❌ Erreur de connexion au serveur.');
    }
});
</script>
{% endblock %}
```

---

### 3️⃣ Ajouter la route `/api/chat` au backend

**Fichier:** `BACKEND/app/api.py`

**Ajouter à la fin du fichier:**

```python
@api_bp.route('/chat', methods=['POST'])
@limiter.limit("30 per minute")
def chat():
    """API pour le widget de chat (placeholder)"""
    data = request.get_json(silent=True)
    if not data or 'message' not in data:
        return jsonify({'error': 'Message requis'}), 400
    
    user_message = data['message'].lower()
    
    # Réponses simples basées sur des mots-clés
    if 'prix' in user_message or 'coût' in user_message or 'combien' in user_message:
        response = "Pour consulter les prix actuels, rendez-vous sur la page 'Prix du Marché'. Vous pouvez filtrer par produit et par région."
    elif 'riz' in user_message:
        # Exemple de réponse avec données réelles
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
    elif 'marché' in user_message or 'marche' in user_message:
        response = "Nous couvrons plusieurs marchés en Guinée. Utilisez la page 'Comparateur' pour comparer les prix entre différents marchés."
    elif 'aide' in user_message or 'help' in user_message:
        response = "Je peux vous aider à trouver des informations sur les prix des produits alimentaires. Posez-moi une question sur un produit spécifique ou consultez nos pages Prix et Comparateur."
    else:
        response = "Je suis l'assistant MarketPrice. Posez-moi une question sur les prix des produits alimentaires en Guinée !"
    
    return jsonify({'response': response})
```

---

### 4️⃣ Configurer CORS dans le backend

**Fichier:** `BACKEND/app/__init__.py`

**Ajouter après les imports:**

```python
from flask_cors import CORS
```

**Dans la fonction `create_app()`, après `app = Flask(__name__)`, ajouter:**

```python
    # Configuration CORS pour permettre les requêtes du frontend
    CORS(app, 
         origins=['http://localhost:3000', 'http://127.0.0.1:3000'],
         supports_credentials=True,
         allow_headers=['Content-Type', 'Authorization'],
         methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'])
```

**Installer la dépendance:**

```bash
pip install flask-cors
```

**Ajouter à `BACKEND/requirements.txt`:**

```
flask-cors>=4.0.0
```

---

## 📋 SOLUTION 2 : Serveur Flask Frontend (Complet)

### Structure à créer

```
frontend/
├── app/
│   ├── __init__.py
│   ├── routes.py
│   ├── api_client.py
│   ├── static/              # Existant
│   └── templates/           # Existant
├── config.py
├── requirements.txt
└── run.py
```

### 1️⃣ Créer `frontend/run.py`

```python
from app import create_app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True, port=3000, host='0.0.0.0')
```

### 2️⃣ Créer `frontend/config.py`

```python
import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-frontend-secret-key'
    BACKEND_API_URL = os.environ.get('BACKEND_API_URL') or 'http://localhost:5000'
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
```

### 3️⃣ Créer `frontend/app/__init__.py`

```python
from flask import Flask
from config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Enregistrer les blueprints
    from app.routes import main_bp, auth_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    
    return app
```

### 4️⃣ Créer `frontend/app/api_client.py`

```python
import requests
from flask import session
from config import Config

class APIClient:
    def __init__(self):
        self.base_url = Config.BACKEND_API_URL
        self.session = requests.Session()
    
    def _get_headers(self):
        """Récupérer les headers avec le token si disponible"""
        headers = {'Content-Type': 'application/json'}
        if 'auth_token' in session:
            headers['Authorization'] = f"Bearer {session['auth_token']}"
        return headers
    
    def login(self, username, password, remember=False):
        """Connexion utilisateur"""
        try:
            response = self.session.post(
                f'{self.base_url}/auth/login',
                json={'username': username, 'password': password, 'remember': remember}
            )
            return response.json(), response.status_code
        except Exception as e:
            return {'success': False, 'message': f'Erreur de connexion: {str(e)}'}, 500
    
    def register(self, username, email, password, password_confirm, role='user'):
        """Inscription utilisateur"""
        try:
            response = self.session.post(
                f'{self.base_url}/auth/register',
                json={
                    'username': username,
                    'email': email,
                    'password': password,
                    'password_confirm': password_confirm,
                    'role': role
                }
            )
            return response.json(), response.status_code
        except Exception as e:
            return {'success': False, 'message': f'Erreur d\'inscription: {str(e)}'}, 500
    
    def logout(self):
        """Déconnexion utilisateur"""
        try:
            response = self.session.post(
                f'{self.base_url}/auth/logout',
                headers=self._get_headers()
            )
            return response.json(), response.status_code
        except Exception as e:
            return {'success': False, 'message': f'Erreur de déconnexion: {str(e)}'}, 500
    
    def get_produits(self):
        """Récupérer la liste des produits"""
        try:
            response = self.session.get(f'{self.base_url}/api/produits')
            return response.json(), response.status_code
        except Exception as e:
            return [], 500
    
    def get_marches(self):
        """Récupérer la liste des marchés"""
        try:
            response = self.session.get(f'{self.base_url}/api/marches')
            return response.json(), response.status_code
        except Exception as e:
            return [], 500
    
    def get_prix(self, produit_id=None, marche_id=None, region=None):
        """Récupérer les prix avec filtres"""
        try:
            params = {}
            if produit_id:
                params['produit_id'] = produit_id
            if marche_id:
                params['marche_id'] = marche_id
            
            response = self.session.get(
                f'{self.base_url}/api/prix',
                params=params
            )
            return response.json(), response.status_code
        except Exception as e:
            return [], 500
    
    def get_statistiques(self):
        """Récupérer les statistiques"""
        try:
            response = self.session.get(f'{self.base_url}/api/statistiques')
            return response.json(), response.status_code
        except Exception as e:
            return {}, 500

# Instance globale
api_client = APIClient()
```

### 5️⃣ Créer `frontend/app/routes.py`

```python
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.api_client import api_client

main_bp = Blueprint('main', __name__)
auth_bp = Blueprint('auth', __name__)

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
    
    # Filtrer par région (côté frontend car le backend ne filtre pas par région directement)
    if region:
        entries = [e for e in entries if e.get('ville', '').lower() == region.lower()]
    
    return render_template('prix.html', 
                         entries=entries, 
                         produits=produits, 
                         produit_id=produit_id)

@main_bp.route('/comparaison')
def comparaison():
    """Page de comparaison"""
    produits, _ = api_client.get_produits()
    marches, _ = api_client.get_marches()
    return render_template('comparaison.html', 
                         produits=produits, 
                         marches=marches)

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
        return redirect(url_for('auth.login'))
    
    return render_template('dashboard.html', user=session['user'])

@main_bp.route('/saisie')
def saisie():
    """Page de saisie de prix"""
    if 'user' not in session:
        flash('Vous devez être connecté pour saisir un prix.', 'warning')
        return redirect(url_for('auth.login'))
    
    produits, _ = api_client.get_produits()
    marches, _ = api_client.get_marches()
    return render_template('saisie.html', produits=produits, marches=marches)

@main_bp.route('/rapports')
def rapports():
    """Page de rapports"""
    if 'user' not in session:
        flash('Vous devez être connecté pour accéder aux rapports.', 'warning')
        return redirect(url_for('auth.login'))
    
    return render_template('rapports.html')

@main_bp.route('/admin')
def admin_dashboard():
    """Tableau de bord admin"""
    if 'user' not in session or session['user'].get('role') != 'admin':
        flash('Accès non autorisé.', 'danger')
        return redirect(url_for('main.index'))
    
    return render_template('admin.html')

# ==================== ROUTES AUTHENTIFICATION ====================

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Page de connexion"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = request.form.get('remember') == 'on'
        
        result, status = api_client.login(username, password, remember)
        
        if result.get('success'):
            # Stocker les infos utilisateur en session
            session['user'] = result.get('user')
            session['auth_token'] = result.get('token')  # Si JWT
            
            flash(result.get('message'), 'success')
            
            # Rediriger vers la page demandée ou le dashboard
            next_page = request.args.get('next')
            return redirect(next_page or url_for('main.dashboard'))
        else:
            flash(result.get('message'), 'danger')
    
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
            flash(result.get('message'), 'success')
            return redirect(url_for('auth.login'))
        else:
            flash(result.get('message'), 'danger')
    
    return render_template('auth/register.html')

@auth_bp.route('/logout')
def logout():
    """Déconnexion"""
    api_client.logout()
    session.clear()
    flash('Vous avez été déconnecté avec succès.', 'info')
    return redirect(url_for('main.index'))
```

### 6️⃣ Créer `frontend/requirements.txt`

```
Flask>=3.0.0
requests>=2.31.0
python-dotenv>=1.0.0
```

### 7️⃣ Modifier `base.html` pour gérer les sessions

**Remplacer:**

```html
{% if current_user.is_authenticated %}
```

**Par:**

```html
{% if session.get('user') %}
```

**Et:**

```html
{{ current_user.username }}
```

**Par:**

```html
{{ session.get('user', {}).get('username') }}
```

---

## 🚀 DÉMARRAGE

### Backend
```bash
cd BACKEND
python run.py
# Serveur sur http://localhost:5000
```

### Frontend (Solution 1 - AJAX)
Ouvrir directement `frontend/MarketPrice-Guin-e/app/templates/index.html` dans un navigateur avec un serveur HTTP simple:

```bash
cd frontend/MarketPrice-Guin-e/app
python -m http.server 3000
# Ouvrir http://localhost:3000/templates/index.html
```

### Frontend (Solution 2 - Flask)
```bash
cd frontend
pip install -r requirements.txt
python run.py
# Serveur sur http://localhost:3000
```

---

## ✅ TESTS À EFFECTUER

1. ✅ Connexion utilisateur
2. ✅ Inscription utilisateur
3. ✅ Déconnexion
4. ✅ Affichage des prix
5. ✅ Filtrage par région/produit
6. ✅ Widget de chat
7. ✅ Navigation entre les pages
8. ✅ Gestion des sessions

---

## 📝 NOTES IMPORTANTES

- **CORS:** Essentiel pour Solution 1 (AJAX)
- **Sessions:** Utiliser `credentials: 'include'` dans fetch()
- **Ports:** Backend (5000), Frontend (3000)
- **Sécurité:** Changer les SECRET_KEY en production

---

**Auteur:** Antigravity AI  
**Date:** 2026-02-10
