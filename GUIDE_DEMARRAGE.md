# Guide de démarrage rapide - MarketPrice Guinée

## 🚀 Démarrage en 5 minutes

### 1. Installation des dépendances

```bash
# Créer l'environnement virtuel
python -m venv venv

# Activer l'environnement (Windows)
venv\Scripts\activate

# Installer les dépendances
pip install -r requirements.txt
```

### 2. Initialisation de la base de données

```bash
python scripts/init_data.py
```

Cette commande crée :
- ✅ Les produits de base (riz, huile, oignon, etc.)
- ✅ Les marchés de référence (Madina, Niger, Cosa, etc.)
- ✅ Un utilisateur admin (username: `admin`, password: `admin123`)

### 3. Lancer l'application

```bash
python run.py
```

L'application sera accessible sur : **http://localhost:5000**

## 📋 Premiers pas

### Connexion

1. Allez sur http://localhost:5000
2. Cliquez sur "Connexion"
3. Utilisez les identifiants admin :
   - **Username:** `admin`
   - **Password:** `admin123`

### Ajouter des prix

1. Connectez-vous
2. Allez dans "Saisie"
3. Sélectionnez un produit, un marché, entrez le prix et la date
4. Cliquez sur "Enregistrer le prix"

### Visualiser les données

- **Prix** : Liste de tous les prix enregistrés
- **Graphiques** : Évolution des prix dans le temps
- **Comparaison** : Comparer les prix entre marchés
- **Prédiction** : Prédire l'évolution future des prix

## 🎯 Fonctionnalités disponibles

### ✅ Implémentées

- [x] Authentification et inscription
- [x] Saisie manuelle des prix
- [x] Visualisation des prix avec graphiques interactifs
- [x] Comparaison entre marchés
- [x] Prédiction des prix (ML basique)
- [x] Génération de rapports Excel
- [x] API REST pour l'accès aux données
- [x] Module de scraping (structure prête)

### ⏳ À venir

- [ ] Système d'alertes sur les variations
- [ ] Validation communautaire des données
- [ ] Web scraping automatique
- [ ] Application mobile

## 🔧 Configuration avancée

### Base de données PostgreSQL

Créez un fichier `.env` :

```env
SECRET_KEY=votre-cle-secrete
DATABASE_URL=postgresql://user:password@localhost/marketprice
```

### Personnalisation

- **Produits** : Modifiez `scripts/init_data.py` pour ajouter des produits
- **Marchés** : Modifiez `scripts/init_data.py` pour ajouter des marchés
- **Styles** : Modifiez `app/static/css/style.css`

## 📊 Structure des données

### Produits suivis

- Riz (kg)
- Huile de palme (litre)
- Oignon (kg)
- Pomme de terre (kg)
- Manioc (kg)
- Fonio (kg)
- Tomate (kg)
- Arachide (kg)
- Sucre (kg)
- Sel (kg)

### Marchés couverts

- Marché de Madina (Conakry)
- Marché du Niger (Conakry)
- Marché de Cosa (Conakry)
- Marché de Km36 (Kindia)
- Marché central de Kankan
- Marché central de Labé
- Marché central de N'Zérékoré

## 🐛 Résolution de problèmes

### Erreur "Module not found"

```bash
# Réinstaller les dépendances
pip install -r requirements.txt
```

### Erreur de base de données

```bash
# Supprimer la base de données et réinitialiser
del marketprice.db  # Windows
rm marketprice.db   # Linux/Mac
python scripts/init_data.py
```

### Port déjà utilisé

Modifiez le port dans `run.py` :

```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Changez 5000 en 5001
```

## 📚 Documentation API

### Endpoints disponibles

- `GET /api/produits` - Liste des produits
- `GET /api/marches` - Liste des marchés
- `GET /api/prix` - Liste des prix (avec filtres)
- `POST /api/prix/ajouter` - Ajouter un prix (authentification requise)
- `GET /api/statistiques` - Statistiques générales

### Exemple d'utilisation

```bash
# Obtenir tous les produits
curl http://localhost:5000/api/produits

# Obtenir les prix d'un produit
curl http://localhost:5000/api/prix?produit_id=1
```

## 💡 Conseils

1. **Sécurité** : Changez le mot de passe admin en production
2. **Données** : Ajoutez régulièrement des prix pour améliorer les prédictions
3. **Performance** : Utilisez PostgreSQL pour de grandes quantités de données
4. **Backup** : Sauvegardez régulièrement la base de données

## 📞 Support

Pour toute question ou problème, consultez le README.md principal ou contactez l'équipe du projet.

---

**Bon développement ! 🚀**

