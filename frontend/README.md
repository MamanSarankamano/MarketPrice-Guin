# 🎨 MarketPrice Frontend

Interface utilisateur moderne pour la plateforme MarketPrice Guinée.

---

## 📋 ÉTAT ACTUEL

⚠️ **ATTENTION:** Le frontend dans son état actuel n'est **PAS FONCTIONNEL** sans modifications.

### Problèmes identifiés
- ❌ Formulaires HTML incompatibles avec l'API JSON du backend
- ❌ Absence de serveur pour servir les templates
- ❌ Références `url_for()` cassées
- ❌ Widget de chat appelle une route inexistante

### Documentation complète
Consultez les documents suivants pour plus de détails :
- **`RAPPORT_AUDIT_FRONTEND_BACKEND.md`** - Analyse complète des problèmes
- **`SOLUTION_INTEGRATION.md`** - Solutions détaillées avec code
- **`CHECKLIST_INTEGRATION.md`** - Plan d'action étape par étape

---

## 🏗️ STRUCTURE ACTUELLE

```
frontend/MarketPrice-Guin-e/
├── app/
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css          # Styles Glassmorphism
│   │   ├── js/
│   │   │   └── chat.js            # Widget de chat
│   │   └── img/                   # Images et logos
│   └── templates/
│       ├── auth/
│       │   ├── login.html         # Page de connexion
│       │   └── register.html      # Page d'inscription
│       ├── base.html              # Template de base
│       ├── index.html             # Page d'accueil
│       ├── prix.html              # Liste des prix
│       ├── comparaison.html       # Comparateur de prix
│       ├── dashboard.html         # Tableau de bord utilisateur
│       ├── saisie.html            # Saisie de prix
│       ├── rapports.html          # Génération de rapports
│       ├── about.html             # À propos
│       ├── contact.html           # Contact
│       └── ...
└── instance/                      # Données d'instance (vide)
```

---

## 🚀 OPTIONS DE DÉMARRAGE

### Option 1: Serveur HTTP Simple (Temporaire)

Pour visualiser les templates sans fonctionnalités backend :

```bash
cd app
python -m http.server 3000
```

Puis ouvrir : http://localhost:3000/templates/index.html

⚠️ **Limitations:**
- Aucune fonctionnalité dynamique
- Pas d'authentification
- Pas de communication avec le backend

---

### Option 2: Corrections AJAX (Rapide)

Pour une intégration rapide avec le backend existant.

#### Prérequis
- Backend MarketPrice démarré sur http://localhost:5000
- CORS configuré dans le backend

#### Étapes
1. Suivre les instructions dans `SOLUTION_INTEGRATION.md` Section 1
2. Modifier `login.html` et `register.html`
3. Ajouter la route `/api/chat` dans le backend
4. Démarrer avec un serveur HTTP simple

```bash
cd app
python -m http.server 3000
```

---

### Option 3: Serveur Flask Frontend (Recommandé)

Pour une architecture complète et maintenable.

#### Prérequis
- Python 3.8+
- Backend MarketPrice démarré sur http://localhost:5000

#### Installation

1. **Créer la structure** (suivre `SOLUTION_INTEGRATION.md` Section 2)

```bash
# À la racine du dossier frontend/
touch run.py config.py requirements.txt
mkdir -p app
touch app/__init__.py app/routes.py app/api_client.py
```

2. **Copier le code** depuis `SOLUTION_INTEGRATION.md`

3. **Installer les dépendances**

```bash
pip install -r requirements.txt
```

4. **Configurer les variables d'environnement** (optionnel)

```bash
# Créer un fichier .env
echo "SECRET_KEY=votre-cle-secrete" > .env
echo "BACKEND_API_URL=http://localhost:5000" >> .env
```

5. **Démarrer le serveur**

```bash
python run.py
```

Le frontend sera accessible sur : http://localhost:3000

---

## 🔧 CONFIGURATION

### Variables d'environnement

| Variable | Description | Défaut |
|----------|-------------|--------|
| `SECRET_KEY` | Clé secrète Flask | `dev-frontend-secret-key` |
| `BACKEND_API_URL` | URL du backend API | `http://localhost:5000` |
| `FLASK_ENV` | Environnement Flask | `development` |
| `FLASK_DEBUG` | Mode debug | `True` |

### Configuration CORS (Backend)

Le backend doit autoriser les requêtes depuis le frontend :

```python
# BACKEND/app/__init__.py
from flask_cors import CORS

CORS(app, 
     origins=['http://localhost:3000'],
     supports_credentials=True)
```

---

## 🎨 DESIGN

### Technologies utilisées
- **HTML5** - Structure sémantique
- **CSS3** - Styles personnalisés avec Glassmorphism
- **Bootstrap 5** - Framework CSS
- **Bootstrap Icons** - Icônes
- **Google Fonts (Inter)** - Typographie moderne
- **Chart.js** - Graphiques (prévu)

### Thème
- **Style:** Glassmorphism moderne
- **Couleurs:** Palette harmonieuse avec accents vibrants
- **Typographie:** Inter (Google Fonts)
- **Responsive:** Mobile-first design

### Composants principaux
- Navigation sticky avec dropdown utilisateur
- Cards glassmorphiques pour les produits
- Formulaires stylisés avec validation
- Widget de chat flottant
- Footer complet avec newsletter

---

## 📱 PAGES DISPONIBLES

| Page | Route | Description | Authentification |
|------|-------|-------------|------------------|
| Accueil | `/` | Page d'accueil avec statistiques | Non |
| Prix | `/prix` | Liste des prix avec filtres | Non |
| Comparaison | `/comparaison` | Comparateur de prix | Non |
| À propos | `/about` | Présentation du projet | Non |
| Contact | `/contact` | Formulaire de contact | Non |
| Connexion | `/auth/login` | Authentification | Non |
| Inscription | `/auth/register` | Création de compte | Non |
| Dashboard | `/dashboard` | Tableau de bord utilisateur | **Oui** |
| Saisie | `/saisie` | Ajout de prix | **Oui** |
| Rapports | `/rapports` | Génération de rapports | **Oui** |
| Admin | `/admin` | Administration | **Oui (Admin)** |

---

## 🧪 TESTS

### Tests manuels

1. **Navigation**
   - Vérifier tous les liens de navigation
   - Tester le menu responsive
   - Vérifier les redirections

2. **Authentification**
   - Inscription avec validation
   - Connexion avec credentials valides/invalides
   - Déconnexion
   - Protection des pages authentifiées

3. **Fonctionnalités**
   - Affichage des prix
   - Filtrage par région/produit
   - Widget de chat
   - Génération de rapports

4. **Responsive**
   - Mobile (< 768px)
   - Tablette (768px - 1024px)
   - Desktop (> 1024px)

### Tests automatisés (à implémenter)

```bash
# Tests unitaires
pytest tests/

# Tests d'intégration
pytest tests/integration/

# Tests E2E
playwright test
```

---

## 🐛 DÉBOGAGE

### Problèmes courants

#### Les styles ne se chargent pas
```bash
# Vérifier le chemin des fichiers statiques
# Dans base.html, vérifier :
{{ url_for('static', filename='css/style.css') }}
```

#### Erreur "BuildError"
```bash
# Vérifier que les blueprints sont enregistrés
# Dans app/__init__.py :
app.register_blueprint(main_bp)
app.register_blueprint(auth_bp, url_prefix='/auth')
```

#### Widget de chat ne fonctionne pas
```bash
# Vérifier que la route /api/chat existe dans le backend
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"test"}'
```

#### Sessions ne persistent pas
```bash
# Vérifier les cookies dans DevTools
# Vérifier que credentials: 'include' est dans fetch()
# Vérifier la configuration CORS du backend
```

---

## 📚 DOCUMENTATION TECHNIQUE

### Architecture (Option 3 - Flask Frontend)

```
Frontend (Port 3000)
    ↓
API Client (requests)
    ↓
Backend API (Port 5000)
    ↓
Database (SQLite/PostgreSQL)
```

### Flux d'authentification

```
1. Utilisateur soumet le formulaire de connexion
2. Frontend envoie POST /auth/login au backend
3. Backend valide et retourne JWT/session
4. Frontend stocke le token en session
5. Frontend redirige vers le dashboard
6. Requêtes suivantes incluent le token
```

### Gestion des erreurs

```python
# Dans api_client.py
try:
    response = self.session.post(url, json=data)
    return response.json(), response.status_code
except requests.exceptions.ConnectionError:
    return {'error': 'Backend inaccessible'}, 503
except Exception as e:
    return {'error': str(e)}, 500
```

---

## 🔐 SÉCURITÉ

### Bonnes pratiques implémentées
- ✅ Validation des formulaires côté client
- ✅ Échappement automatique Jinja2
- ✅ HttpOnly cookies (si configuré)
- ✅ HTTPS en production (recommandé)

### À implémenter
- [ ] CSRF protection
- [ ] Rate limiting côté frontend
- [ ] Validation des inputs
- [ ] Sanitization des données utilisateur
- [ ] Content Security Policy (CSP)

---

## 🚀 DÉPLOIEMENT

### Développement

```bash
# Backend
cd BACKEND
python run.py

# Frontend
cd frontend
python run.py
```

### Production (à configurer)

```bash
# Utiliser un serveur WSGI comme Gunicorn
pip install gunicorn

# Démarrer
gunicorn -w 4 -b 0.0.0.0:3000 app:app
```

### Variables d'environnement en production

```bash
export FLASK_ENV=production
export SECRET_KEY="votre-cle-secrete-forte"
export BACKEND_API_URL="https://api.marketprice.gn"
```

---

## 📝 TODO

### Court terme
- [ ] Corriger l'incompatibilité avec le backend
- [ ] Implémenter la gestion des sessions
- [ ] Ajouter la route `/api/chat` dans le backend
- [ ] Tester l'intégration complète

### Moyen terme
- [ ] Ajouter des tests automatisés
- [ ] Améliorer la gestion d'erreurs
- [ ] Optimiser les performances
- [ ] Ajouter un système de cache

### Long terme
- [ ] Migrer vers React/Vue.js
- [ ] Implémenter PWA
- [ ] Ajouter des notifications push
- [ ] Internationalisation (i18n)

---

## 🤝 CONTRIBUTION

### Workflow

1. Créer une branche feature
2. Faire les modifications
3. Tester localement
4. Créer une Pull Request
5. Code review
6. Merge

### Standards de code

- **HTML:** Indentation 4 espaces, sémantique
- **CSS:** BEM naming, mobile-first
- **JavaScript:** ES6+, async/await
- **Python:** PEP 8, type hints

---

## 📞 SUPPORT

**Documentation complète:**
- `RAPPORT_AUDIT_FRONTEND_BACKEND.md`
- `SOLUTION_INTEGRATION.md`
- `CHECKLIST_INTEGRATION.md`

**Équipe:**
- Frontend: [Nom]
- Backend: [Nom]
- DevOps: [Nom]

---

## 📄 LICENCE

[À définir]

---

**Dernière mise à jour:** 2026-02-10  
**Version:** 1.0.0  
**Status:** 🔴 En développement
