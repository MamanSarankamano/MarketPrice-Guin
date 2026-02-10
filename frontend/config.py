"""
Configuration du serveur Flask Frontend
MarketPrice Guinée
"""
import os

class Config:
    """Configuration de l'application frontend"""
    
    # Clé secrète pour les sessions
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-frontend-secret-key-change-in-production'
    
    # URL de l'API Backend
    BACKEND_API_URL = os.environ.get('BACKEND_API_URL') or 'http://localhost:5000'
    
    # Configuration des sessions
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_SECURE = False  # Mettre True en production avec HTTPS
    
    # Configuration Flask
    TEMPLATES_AUTO_RELOAD = True
