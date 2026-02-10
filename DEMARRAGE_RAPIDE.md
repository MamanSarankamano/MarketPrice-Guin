# 🚀 Script de Démarrage Rapide - MarketPrice Guinée

## ✅ Démarrage en 2 Commandes

### Windows (PowerShell)

**Terminal 1 - Backend:**
```powershell
cd BACKEND
python run.py
```

**Terminal 2 - Frontend:**
```powershell
cd frontend
python run.py
```

**Navigateur:**
```
http://localhost:3000
```

---

## 🧪 Tester l'Installation

```powershell
python test_integration.py
```

Ce script vérifie automatiquement :
- ✅ Backend accessible
- ✅ CORS configuré
- ✅ API fonctionnelle
- ✅ Frontend accessible
- ✅ Toutes les pages chargent

---

## 📝 Commandes Utiles

### Installer les dépendances

```powershell
# Backend
cd BACKEND
pip install -r requirements.txt

# Frontend
cd frontend
pip install -r requirements.txt
```

### Vérifier les ports

```powershell
# Vérifier si le port 5000 est utilisé (Backend)
netstat -ano | findstr :5000

# Vérifier si le port 3000 est utilisé (Frontend)
netstat -ano | findstr :3000
```

### Arrêter les serveurs

```
Ctrl + C dans chaque terminal
```

---

## 🐛 Dépannage Rapide

### Erreur: "Address already in use"

**Port 5000 occupé:**
```powershell
# Trouver le processus
netstat -ano | findstr :5000
# Tuer le processus (remplacer PID)
taskkill /PID <PID> /F
```

**Port 3000 occupé:**
```powershell
# Trouver le processus
netstat -ano | findstr :3000
# Tuer le processus (remplacer PID)
taskkill /PID <PID> /F
```

### Erreur: "Module not found"

```powershell
# Réinstaller les dépendances
pip install flask flask-cors requests python-dotenv
```

### Erreur: "CORS policy"

```powershell
# Installer flask-cors dans le backend
cd BACKEND
pip install flask-cors
```

---

## 📚 Documentation

- **Guide complet:** `GUIDE_DEMARRAGE_RAPIDE.md`
- **Implémentation:** `IMPLEMENTATION_TERMINEE.md`
- **Tests:** `python test_integration.py`

---

**Bon développement !** 🚀
