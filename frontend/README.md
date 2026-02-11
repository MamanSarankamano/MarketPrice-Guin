# 🎨 Frontend - MarketPrice Guinée

**Serveur Flask Frontend pour MarketPrice Guinée**

---

## ✅ ÉTAT ACTUEL : OPÉRATIONNEL

Le frontend est maintenant **100% compatible** avec le backend !

### Ce qui fonctionne :
- ✅ **Serveur Flask** configuré sur le port 3000
- ✅ **Communication avec le backend** via API REST
- ✅ **Authentification** (inscription, connexion, déconnexion)
- ✅ **Toutes les pages** accessibles et fonctionnelles
- ✅ **Widget de chat** opérationnel
- ✅ **Design Glassmorphism** 100% préservé

---

## 🚀 DÉMARRAGE RAPIDE

### Prérequis
- Python 3.8+
- Backend démarré sur le port 5000

### Installation

```bash
# Installer les dépendances
pip install -r requirements.txt
```

### Démarrage

```bash
# Démarrer le serveur frontend
python run.py
```

Le frontend sera accessible sur : **http://localhost:3000**

---

## 📁 STRUCTURE

```
frontend/
├── run.py                    # Point d'entrée du serveur
├── config.py                 # Configuration
├── requirements.txt          # Dépendances Python
├── app/
│   ├── __init__.py          # Factory Flask
│   ├── routes.py            # Routes (15 routes)
│   └── api_client.py        # Client API backend
└── MarketPrice-Guin-e/
    └── app/
        ├── static/          # CSS, JS, Images (INTACTS)
        └── templates/       # Templates HTML (INTACTS)
```

---

## 🔗 ROUTES DISPONIBLES

### Pages Publiques
- `/` - Accueil
- `/prix` - Liste des prix
- `/comparaison` - Comparateur de prix
- `/about` - À propos
- `/contact` - Contact
- `/prediction` - Prédictions
- `/graphique` - Graphiques

### Authentification
- `/auth/login` - Connexion
- `/auth/register` - Inscription
- `/auth/logout` - Déconnexion

### Pages Protégées (connexion requise)
- `/dashboard` - Tableau de bord utilisateur
- `/saisie` - Saisie de prix
- `/rapports` - Rapports
- `/dashboard_pro` - Dashboard professionnel
- `/admin` - Administration (admin uniquement)

---

## 🔧 CONFIGURATION

### Variables d'environnement (optionnel)

Créer un fichier `.env` :

```env
SECRET_KEY=votre-cle-secrete
BACKEND_API_URL=http://localhost:5000
```

### Configuration par défaut

- **Port Frontend:** 3000
- **Port Backend:** 5000
- **URL Backend:** http://localhost:5000

---

## 🐛 DÉPANNAGE

### Erreur: "Connection refused"
**Solution:** Vérifier que le backend est démarré.

### Erreur: "Template not found"
**Solution:** Vérifier la structure des dossiers `frontend/MarketPrice-Guin-e/app/templates/`.

### Erreur: "Port already in use"
**Solution:** Changer le port dans `run.py` (ex: 3001).

---

## 🎯 COMMENT ÇA FONCTIONNE

### Flux de données

1. L'utilisateur visite une page
2. Le frontend Flask reçoit la requête
3. Le frontend appelle l'API backend
4. Le backend retourne des données JSON
5. Le frontend transforme le JSON en objets
6. Le frontend rend le template HTML
7. Le navigateur affiche la page

---

**Créé par:** Antigravity AI  
**Date:** 2026-02-10  
**Status:** ✅ Opérationnel
