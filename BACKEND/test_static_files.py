"""
Script de test pour vérifier que les fichiers statiques sont bien servis
"""
from app import create_app

app = create_app()

if __name__ == '__main__':
    print("Test des fichiers statiques")
    print("=" * 50)
    
    with app.app_context():
        from flask import url_for
        css_url = url_for('static', filename='css/style.css')
        print(f"URL du CSS générée: {css_url}")
        print(f"URL complète: http://localhost:5000{css_url}")
        print("\nPour tester:")
        print("1. Lance le serveur: python run.py")
        print("2. Ouvre dans ton navigateur: http://localhost:5000/test-static")
        print("3. Clique sur le lien CSS pour voir si le fichier est accessible")

