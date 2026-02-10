# MarketPrice Guinée

Plateforme nationale de suivi, d'analyse et de prédiction des prix des denrées alimentaires en République de Guinée.

## 📋 Description

MarketPrice Guinée est une application web développée pour répondre au problème d'instabilité des prix des denrées alimentaires sur les marchés locaux guinéens. La plateforme permet de :

- Collecter et centraliser les données de prix
- Visualiser l'évolution des prix avec des graphiques interactifs
- Comparer les prix entre différents marchés
- Générer des rapports d'analyse
- Prédire les tendances de prix

## ⚠️ IMPORTANT - AUDIT FRONTEND/BACKEND (2026-02-10)

**🚨 ATTENTION:** Le frontend et le backend sont actuellement **INCOMPATIBLES** et nécessitent des corrections avant utilisation.

### Problème identifié
Le backend est configuré comme une **API JSON pure**, tandis que le frontend utilise des **formulaires HTML classiques**. Cette incompatibilité empêche l'authentification et la communication entre les deux composants.

### Documentation complète disponible

📚 **Commencez par lire:** `APERCU_RAPIDE.md` (2 minutes)

Puis consultez selon vos besoins:

| Document | Description | Temps |
|----------|-------------|-------|
| **INDEX.md** | Guide de navigation de toute la documentation | 5 min |
| **RESUME_VISUEL.md** | Vue d'ensemble graphique de l'audit | 5 min |
| **RAPPORT_AUDIT_FRONTEND_BACKEND.md** | Analyse détaillée des problèmes | 20 min |
| **SOLUTION_INTEGRATION.md** | Code complet des solutions | 30 min |
| **CHECKLIST_INTEGRATION.md** | Plan d'action avec checkboxes | 10 min |
| **frontend/README.md** | Documentation du frontend | 15 min |

### Solutions proposées

**Option 1 - Rapide (2-3 heures):** Modification AJAX des formulaires  
**Option 2 - Complète (6-8 heures):** Serveur Flask frontend (Recommandé)  
**Option 3 - Long terme (2-3 semaines):** Migration vers SPA (React/Vue)

➡️ **Tout le code nécessaire est fourni dans `SOLUTION_INTEGRATION.md`**

### État actuel

- ✅ **Backend (BACKEND/):** Fonctionnel - API JSON complète
- ❌ **Frontend (frontend/):** Non fonctionnel - Nécessite corrections
- ❌ **Intégration:** Impossible sans modifications

**Pour démarrer rapidement:** Suivez `CHECKLIST_INTEGRATION.md`

---

## 🚀 Installation

### Prérequis

- Python 3.8 ou supérieur
- pip (gestionnaire de paquets Python)

### Étapes d'installation

1. **Cloner le projet** (ou télécharger les fichiers)

2. **Créer un environnement virtuel**

```bash
python -m venv venv
```

3. **Activer l'environnement virtuel**

Sur Windows :
```bash
venv\Scripts\activate
```

Sur Linux/Mac :
```bash
source venv/bin/activate
```

4. **Installer les dépendances**

```bash
pip install -r requirements.txt
```

5. **Initialiser la base de données**

```bash
python scripts/init_data.py
```

Cette commande créera :
- Les produits de base (riz, huile, oignon, etc.)
- Les marchés de référence (Madina, Niger, Cosa, etc.)
- Un utilisateur admin par défaut (username: `admin`, password: `admin123`)

6. **Créer un fichier `.env`** (optionnel)

```env
SECRET_KEY=votre-cle-secrete-ici
DATABASE_URL=sqlite:///marketprice.db
```

## 🏃 Exécution

Pour lancer l'application :

```bash
python run.py
```

L'application sera accessible à l'adresse : `http://localhost:5000`

## 📁 Structure du projet

```
Projet_python_groupe7/
├── app/
│   ├── __init__.py          # Configuration Flask
│   ├── models.py            # Modèles de données (User, Produit, Marche, PriceEntry)
│   ├── routes.py            # Routes principales
│   ├── auth.py              # Authentification
│   ├── api.py               # API REST
│   ├── templates/           # Templates HTML
│   └── static/              # Fichiers statiques (CSS, JS)
├── scraper/
│   ├── __init__.py
│   └── web_scraper.py       # Module de scraping web
├── scripts/
│   └── init_data.py         # Script d'initialisation
├── data/                    # Données collectées
├── requirements.txt          # Dépendances Python
├── run.py                   # Point d'entrée
└── README.md                # Ce fichier
```

## 🎯 Fonctionnalités

### Fonctionnalités principales

- ✅ **Inscription et authentification** des utilisateurs
- ✅ **Saisie manuelle** des prix par produit, marché et date
- ✅ **Tableau de bord** avec statistiques
- ✅ **Visualisation** des prix avec graphiques interactifs (Plotly)
- ✅ **Comparaison** des prix entre marchés
- ✅ **Génération de rapports** au format Excel
- ✅ **API REST** pour l'accès aux données

### Fonctionnalités à venir

- ⏳ Module de prédiction des prix (ML)
- ⏳ Système de validation communautaire
- ⏳ Alertes sur les variations importantes
- ⏳ Web scraping automatique
- ⏳ Application mobile

## 👥 Utilisateurs

### Types de comptes

- **user** : Utilisateur standard
- **contributor** : Contributeur actif
- **ong** : ONG / Institution
- **admin** : Administrateur

## 🔧 Configuration

### Base de données

Par défaut, l'application utilise SQLite. Pour utiliser PostgreSQL ou MySQL, modifiez la variable `DATABASE_URL` dans le fichier `.env`.

### Sécurité

⚠️ **Important** : Changez le `SECRET_KEY` en production et le mot de passe de l'utilisateur admin par défaut.

## 📊 Données

### Produits suivis

- Riz
- Huile de palme
- Oignon
- Pomme de terre
- Manioc
- Fonio
- Tomate
- Arachide
- Sucre
- Sel

### Marchés couverts

- Marché de Madina (Conakry)
- Marché du Niger (Conakry)
- Marché de Cosa (Conakry)
- Marché de Km36 (Kindia)
- Marché central de Kankan
- Marché central de Labé
- Marché central de N'Zérékoré

## 🤝 Contribution

Pour contribuer au projet :

1. Ajoutez des prix via l'interface de saisie
2. Validez les données existantes
3. Signalez les erreurs ou suggestions

## 📝 Licence

Ce projet est développé dans le cadre d'un projet académique pour la République de Guinée.

## 📧 Contact

Pour toute question ou suggestion, contactez l'équipe du projet.

---

**MarketPrice Guinée** - Données transparentes pour une meilleure économie locale 🇬🇳

