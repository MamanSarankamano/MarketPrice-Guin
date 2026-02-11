"""
Client API pour communiquer avec le Backend
MarketPrice Guinée
"""
import requests
from flask import session
import sys
import os

# Ajouter le répertoire parent au path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config

class APIClient:
    """Client pour interagir avec l'API Backend"""
    
    def __init__(self):
        self.base_url = Config.BACKEND_API_URL
    
    def _get_cookies(self):
        """Récupérer les cookies backend stockés en session"""
        return session.get('backend_cookies', {})
    
    def login(self, username, password, remember=False):
        """Connexion utilisateur"""
        try:
            # Créer une nouvelle session requests pour isoler la connexion
            req_session = requests.Session()
            response = req_session.post(
                f'{self.base_url}/auth/login',
                json={'username': username, 'password': password, 'remember': remember},
                timeout=10
            )
            
            try:
                data = response.json()
            except ValueError:
                print(f"Erreur API (Login): Réponse non-JSON reçue. Status: {response.status_code}")
                print(f"Contenu: {response.text[:500]}...") # Log first 500 chars
                return {'success': False, 'message': f'Erreur serveur ({response.status_code}): Réponse invalide'}, response.status_code, {}

            # Retourner le JSON, le status, ET les cookies
            return data, response.status_code, req_session.cookies.get_dict()
        except requests.exceptions.ConnectionError:
            return {'success': False, 'message': 'Impossible de contacter le serveur backend. Vérifiez qu\'il est bien lancé sur le port 5000.'}, 503, {}
        except Exception as e:
            return {'success': False, 'message': f'Erreur de connexion au backend: {str(e)}'}, 500, {}
    
    def register(self, username, email, password, password_confirm, role='user'):
        """Inscription utilisateur"""
        try:
            response = requests.post(
                f'{self.base_url}/auth/register',
                json={
                    'username': username,
                    'email': email,
                    'password': password,
                    'password_confirm': password_confirm,
                    'role': role
                },
                timeout=10
            )
            
            try:
                data = response.json()
            except ValueError:
                print(f"Erreur API (Register): Réponse non-JSON reçue. Status: {response.status_code}")
                print(f"Contenu: {response.text[:500]}...")
                return {'success': False, 'message': f'Erreur serveur ({response.status_code}): Réponse invalide'}, response.status_code

            return data, response.status_code
        except requests.exceptions.ConnectionError:
             return {'success': False, 'message': 'Impossible de contacter le serveur backend. Vérifiez qu\'il est bien lancé.'}, 503
        except Exception as e:
            return {'success': False, 'message': f'Erreur d\'inscription: {str(e)}'}, 500
    
    def logout(self):
        """Déconnexion utilisateur"""
        try:
            response = requests.post(
                f'{self.base_url}/auth/logout',
                cookies=self._get_cookies()
            )
            return response.json(), response.status_code
        except Exception as e:
            return {'success': False, 'message': f'Erreur de déconnexion: {str(e)}'}, 500
    
    def get_produits(self):
        """Récupérer la liste des produits"""
        try:
            response = requests.get(
                f'{self.base_url}/api/produits',
                cookies=self._get_cookies(),
                timeout=5
            )
            if response.status_code == 200:
                try:
                    return response.json(), response.status_code
                except ValueError:
                    print(f"Erreur API (Produits): JSON invalide. {response.text[:200]}")
                    return [], 500
            return [], response.status_code
        except Exception as e:
            print(f"Erreur get_produits: {e}")
            return [], 500
    
    def get_marches(self):
        """Récupérer la liste des marchés"""
        try:
            response = requests.get(
                f'{self.base_url}/api/marches',
                cookies=self._get_cookies(),
                timeout=5
            )
            if response.status_code == 200:
                try:
                    return response.json(), response.status_code
                except ValueError:
                    return [], 500
            return [], response.status_code
        except Exception as e:
            print(f"Erreur get_marches: {e}")
            return [], 500
    
    def get_prix(self, produit_id=None, marche_id=None, region=None):
        """Récupérer les prix avec filtres"""
        try:
            params = {}
            if produit_id:
                params['produit_id'] = produit_id
            if marche_id:
                params['marche_id'] = marche_id
            
            response = requests.get(
                f'{self.base_url}/api/prix',
                params=params,
                cookies=self._get_cookies(),
                timeout=5
            )
            if response.status_code == 200:
                try:
                    return response.json(), response.status_code
                except ValueError:
                    return [], 500
            return [], response.status_code
        except Exception as e:
            print(f"Erreur get_prix: {e}")
            return [], 500
    
    def get_statistiques(self):
        """Récupérer les statistiques"""
        try:
            response = requests.get(
                f'{self.base_url}/api/statistiques',
                cookies=self._get_cookies(),
                timeout=5
            )
            if response.status_code == 200:
                try:
                    return response.json(), response.status_code
                except ValueError:
                    return {}, 500
            return {}, response.status_code
        except Exception as e:
            print(f"Erreur get_statistiques: {e}")
            return {}, 500
    
    def get_comparaison(self, produit_id, marche_ids=None):
        """Récupérer la comparaison de prix"""
        try:
            params = {'produit_id': produit_id}
            if marche_ids:
                params['marche_ids'] = marche_ids
            
            response = requests.get(
                f'{self.base_url}/api/comparaison',
                params=params,
                cookies=self._get_cookies(),
                timeout=5
            )
            if response.status_code == 200:
                try:
                    return response.json(), response.status_code
                except ValueError:
                    return [], 500
            return [], response.status_code
        except Exception as e:
            print(f"Erreur get_comparaison: {e}")
            return [], 500
    
    def ajouter_prix(self, produit_id, marche_id, prix, date, notes=''):
        """Ajouter un prix"""
        try:
            response = requests.post(
                f'{self.base_url}/api/prix/ajouter',
                json={
                    'produit_id': produit_id,
                    'marche_id': marche_id,
                    'prix': prix,
                    'date': date,
                    'notes': notes
                },
                cookies=self._get_cookies(),
                timeout=10
            )
            
            try:
                return response.json(), response.status_code
            except ValueError:
                return {'success': False, 'message': f'Erreur serveur ({response.status_code}): Réponse invalide'}, response.status_code
        except requests.exceptions.ConnectionError:
            return {'success': False, 'message': 'Impossible de contacter le serveur backend'}, 503
        except Exception as e:
            return {'success': False, 'message': f'Erreur: {str(e)}'}, 500

# Instance globale
api_client = APIClient()
