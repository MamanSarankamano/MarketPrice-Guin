"""
Module de prédiction des prix pour MarketPrice Guinée
Utilise des modèles de machine learning simples pour prédire les tendances
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
from app.models import PriceEntry, Produit, Marche
from app import db


class PricePredictor:
    """Classe pour prédire les prix futurs basée sur les données historiques"""
    
    def __init__(self):
        self.model = LinearRegression()
        self.scaler = StandardScaler()
    
    def prepare_data(self, entries):
        """
        Préparer les données pour l'entraînement
        entries: liste d'objets PriceEntry
        """
        if len(entries) < 3:
            return None, None
        
        # Créer un DataFrame
        data = []
        for entry in entries:
            data.append({
                'date': entry.date,
                'prix': entry.prix,
                'jour_semaine': entry.date.weekday(),
                'mois': entry.date.month,
                'jour_mois': entry.date.day
            })
        
        df = pd.DataFrame(data)
        df = df.sort_values('date')
        
        # Créer des features temporelles
        df['jours_ecoules'] = (df['date'] - df['date'].min()).dt.days
        df['prix_moyen_7j'] = df['prix'].rolling(window=7, min_periods=1).mean()
        df['prix_moyen_30j'] = df['prix'].rolling(window=30, min_periods=1).mean()
        
        # Remplir les NaN
        df = df.bfill().ffill()
        
        # Features pour l'entraînement
        features = ['jours_ecoules', 'jour_semaine', 'mois', 'prix_moyen_7j', 'prix_moyen_30j']
        X = df[features].values
        y = df['prix'].values
        
        return X, y
    
    def train(self, entries):
        """Entraîner le modèle sur les données historiques"""
        X, y = self.prepare_data(entries)
        
        if X is None or len(X) < 3:
            return False
        
        # Normaliser les features
        X_scaled = self.scaler.fit_transform(X)
        
        # Entraîner le modèle
        self.model.fit(X_scaled, y)
        return True
    
    def predict(self, entries, jours_futurs=7):
        """
        Prédire les prix pour les prochains jours
        Retourne une liste de dictionnaires avec les prédictions
        """
        if not self.train(entries):
            return []
        
        # Préparer les dernières données
        X, y = self.prepare_data(entries)
        if X is None:
            return []
        
        # Dernière date
        derniere_date = max(entry.date for entry in entries)
        
        predictions = []
        
        for i in range(1, jours_futurs + 1):
            date_prediction = derniere_date + timedelta(days=i)
            
            # Calculer les features pour cette date
            jours_ecoules = (date_prediction - entries[0].date).days
            
            # Calculer les moyennes mobiles basées sur les dernières données
            derniers_prix = [e.prix for e in entries[-7:]]
            prix_moyen_7j = np.mean(derniers_prix) if derniers_prix else entries[-1].prix
            
            derniers_prix_30 = [e.prix for e in entries[-30:]]
            prix_moyen_30j = np.mean(derniers_prix_30) if derniers_prix_30 else entries[-1].prix
            
            # Créer le vecteur de features
            features = np.array([[
                jours_ecoules,
                date_prediction.weekday(),
                date_prediction.month,
                prix_moyen_7j,
                prix_moyen_30j
            ]])
            
            # Normaliser et prédire
            features_scaled = self.scaler.transform(features)
            prix_pred = self.model.predict(features_scaled)[0]
            
            predictions.append({
                'date': date_prediction,
                'prix_pred': max(0, prix_pred),  # S'assurer que le prix n'est pas négatif
                'jour_semaine': date_prediction.strftime('%A')
            })
        
        return predictions
    
    def detect_tendance(self, entries):
        """
        Détecter la tendance actuelle (hausse, baisse, stabilité)
        Retourne un dictionnaire avec la tendance et le pourcentage de variation
        """
        if len(entries) < 2:
            return {'tendance': 'insuffisant', 'variation': 0}
        
        # Comparer les 7 derniers jours avec les 7 jours précédents
        if len(entries) >= 14:
            recent = entries[-7:]
            precedent = entries[-14:-7]
        else:
            # Utiliser ce qu'on a
            mid = len(entries) // 2
            recent = entries[mid:]
            precedent = entries[:mid]
        
        prix_moyen_recent = np.mean([e.prix for e in recent])
        prix_moyen_precedent = np.mean([e.prix for e in precedent])
        
        variation = ((prix_moyen_recent - prix_moyen_precedent) / prix_moyen_precedent) * 100
        
        if variation > 5:
            tendance = 'hausse'
        elif variation < -5:
            tendance = 'baisse'
        else:
            tendance = 'stabilité'
        
        return {
            'tendance': tendance,
            'variation': round(variation, 2),
            'prix_moyen_actuel': round(prix_moyen_recent, 2),
            'prix_moyen_precedent': round(prix_moyen_precedent, 2)
        }


def get_predictions(produit_id, marche_id=None, jours=7):
    """
    Fonction utilitaire pour obtenir les prédictions de prix
    """
    query = PriceEntry.query.filter_by(produit_id=produit_id, is_validated=True)
    
    if marche_id:
        query = query.filter_by(marche_id=marche_id)
    
    # Optimisation: Limiter l'historique aux 6 derniers mois
    six_months_ago = datetime.now() - timedelta(days=180)
    query = query.filter(PriceEntry.date >= six_months_ago.date())
    
    entries = query.order_by(PriceEntry.date).all()
    
    if len(entries) < 3:
        return None, "Pas assez de données historiques pour faire une prédiction"
    
    predictor = PricePredictor()
    predictions = predictor.predict(entries, jours_futurs=jours)
    tendance = predictor.detect_tendance(entries)
    
    return {
        'predictions': predictions,
        'tendance': tendance,
        'derniere_date': entries[-1].date.isoformat()
    }, None

