## Documentation API Backend - MarketPrice Guinée

### Base

- **URL de base en local** : `http://localhost:5000`
- **Préfixe API** : `/api`
- Toutes les réponses sont au format **JSON**.

---

### Authentification

#### `POST /api/auth/register`

- **Description** : Inscription d'un nouvel utilisateur.
- **Corps JSON** :
  - `username` *(string, requis)*
  - `email` *(string, requis)*
  - `password` *(string, requis)*
  - `role` *(string, optionnel, défaut: `"user"`)* – valeurs possibles : `user`, `contributor`, `admin`, `ong`
- **Réponse 201** :
  - `{ "success": true, "message": "...", "user_id": <int> }`
- **Erreurs possibles** :
  - `400` : données manquantes
  - `409` : username ou email déjà utilisés

#### `POST /api/auth/login`

- **Description** : Connexion d'un utilisateur existant.
- **Corps JSON** :
  - `username` *(string, requis)*
  - `password` *(string, requis)*
- **Réponse 200** :
  ```json
  {
    "success": true,
    "message": "Connexion réussie",
    "user": {
      "id": 1,
      "username": "admin",
      "role": "admin"
    }
  }
  ```
- **Erreur 401** : identifiants invalides.

#### `POST /api/auth/logout`

- **Description** : Déconnexion de l'utilisateur connecté.
- **Auth requise** : oui (session/flask-login).
- **Réponse 200** :
  - `{ "success": true, "message": "Déconnexion réussie" }`

---

### Référentiels : Produits & Marchés

#### `GET /api/produits`

- **Description** : Liste tous les produits.
- **Réponse 200** : tableau de produits
  ```json
  [
    {
      "id": 1,
      "nom": "Riz",
      "categorie": "céréales",
      "unite": "kg"
    },
    ...
  ]
  ```

#### `GET /api/marches`

- **Description** : Liste tous les marchés.
- **Réponse 200** :
  ```json
  [
    {
      "id": 1,
      "nom": "Marché de Madina",
      "ville": "Conakry",
      "region": "Conakry",
      "type_marche": "urbain"
    },
    ...
  ]
  ```

---

### Prix

#### `GET /api/prix`

- **Description** : Récupère les entrées de prix **validées** (`is_validated = true`), avec filtres optionnels.
- **Paramètres de requête** :
  - `produit_id` *(int, optionnel)*
  - `marche_id` *(int, optionnel)*
  - `date_debut` *(string `YYYY-MM-DD`, optionnel)*
  - `date_fin` *(string `YYYY-MM-DD`, optionnel)*
- **Réponse 200** :
  ```json
  [
    {
      "id": 1,
      "produit": "Riz",
      "marche": "Marché de Madina",
      "ville": "Conakry",
      "prix": 5000,
      "unite": "kg",
      "devise": "GNF",
      "date": "2026-02-01",
      "source": "manual"
    },
    ...
  ]
  ```

#### `POST /api/prix/ajouter`

- **Description** : Ajout d'un prix par un utilisateur authentifié.
- **Auth requise** : oui (session flask-login).
- **Corps JSON** :
  - `produit_id` *(int, requis)*
  - `marche_id` *(int, requis)*
  - `prix` *(float, requis, > 0)*
  - `date` *(string `YYYY-MM-DD`, requis)*
  - `notes` *(string, optionnel)*
- **Réponses** :
  - `201` : `{ "success": true, "message": "Prix ajouté avec succès", "id": <int> }`
  - `400` : prix non valide ou données incorrectes.
  - `401` : utilisateur non authentifié.

---

### Comparaison & Statistiques

#### `GET /api/comparaison`

- **Description** : Compare le dernier prix d'un produit entre plusieurs marchés.
- **Paramètres de requête** :
  - `produit_id` *(int, requis)*
  - `marche_ids` *(int, optionnel, répétable : `marche_ids=1&marche_ids=2`)*  
    - Si absent : tous les marchés sont pris en compte.
- **Réponse 200** :
  ```json
  [
    {
      "marche": "Marché de Madina",
      "marche_id": 1,
      "ville": "Conakry",
      "prix": 5000,
      "unite": "kg",
      "devise": "GNF",
      "date": "2026-02-01"
    },
    ...
  ]
  ```
- **Erreur 400** : si `produit_id` manquant.

#### `GET /api/statistiques`

- **Description** : Statistiques globales sur les données de prix.
- **Réponse 200** :
  ```json
  {
    "total_produits": 10,
    "total_marches": 7,
    "total_entries": 120,
    "prix_moyens": [
      {
        "produit": "Riz",
        "prix_moyen": 5200.5,
        "unite": "kg"
      },
      ...
    ]
  }
  ```

---

### Bonnes pratiques d'utilisation

- Toujours **se connecter** (login) avant d'appeler `POST /api/prix/ajouter` depuis un client qui gère les cookies.
- Utiliser les paramètres `date_debut` et `date_fin` pour limiter le volume de données retournées par `GET /api/prix`.
- Pour les tableaux de bord frontend, privilégier :
  - `GET /api/statistiques` pour les cartes de synthèse.
  - `GET /api/prix` et `GET /api/comparaison` pour les graphiques.




