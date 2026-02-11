# MarketPrice Guinée

Plateforme nationale de suivi, d'analyse et de prédiction des prix des denrées alimentaires en République de Guinée.

---

## ✅ ÉTAT DU PROJET : OPÉRATIONNEL

Le projet est composé de deux parties qui fonctionnent ensemble :
- **Backend (API)** : Gestion des données, base de données, authentification.
- **Frontend (Web)** : Interface utilisateur moderne (Glassmorphism).

Les deux composants sont maintenant **100% compatibles** et configurés pour fonctionner ensemble.

---

## 🚀 DÉMARRAGE RAPIDE

Pour lancer l'application, vous devez ouvrir **deux terminaux**.

### 1. Démarrer le Backend

Dans le premier terminal :

```bash
cd BACKEND
python run.py
```

*Attendez de voir :* `✅ CORS configuré pour le frontend sur le port 3000`

### 2. Démarrer le Frontend

Dans le second terminal :

```bash
cd frontend
python run.py
```

*Attendez de voir :* `* Running on http://0.0.0.0:3000`

### 3. Utiliser l'application

Ouvrez votre navigateur à l'adresse : **http://localhost:3000**

---

## 📋 Description

MarketPrice Guinée permet de :
- Collecter et centraliser les données de prix
- Visualiser l'évolution des prix avec des graphiques interactifs
- Comparer les prix entre différents marchés (Madina, Niger, Cosa, Km36, etc.)
- Générer des rapports d'analyse
- Prédire les tendances de prix

## 📂 Structure du projet

```
ProjetG7/
├── BACKEND/                  # API Flask + Base de données
│   ├── app/
│   │   ├── api.py           # Routes API
│   │   ├── auth.py          # Authentification
│   │   └── models.py        # Modèles BD
│   └── run.py               # Point d'entrée Backend
│
├── frontend/                 # Serveur Web Flask (Interface)
│   ├── app/
│   │   ├── routes.py        # Routes Web
│   │   └── api_client.py    # Client API
│   ├── MarketPrice-Guin-e/  # Fichiers sources Design
│   │   └── app/templates/   # Fichiers HTML
│   └── run.py               # Point d'entrée Frontend
│
└── test_integration.py       # Script de vérification automatique
```

## 🛠️ Installation initiale

Si vous venez de récupérer le projet :

1.  **Cloner le dépôt**
2.  **Créer un environnement virtuel** : `python -m venv venv`
3.  **Activer l'environnement** : `venv\Scripts\activate` (Windows) ou `source venv/bin/activate` (Linux/Mac)
4.  **Installer les dépendances** :
    ```bash
    cd BACKEND && pip install -r requirements.txt
    cd ../frontend && pip install -r requirements.txt
    ```

## 🧪 Tests

Pour vérifier que tout fonctionne correctement, lancez le script de test automatique :

```bash
python test_integration.py
```

## 👥 Accès

-   **Frontend** : http://localhost:3000
-   **Backend API** : http://localhost:5000

## 📝 Licence

Ce projet est développé dans le cadre d'un projet académique pour la République de Guinée.

---

**MarketPrice Guinée** - Données transparentes pour une meilleure économie locale 🇬🇳
