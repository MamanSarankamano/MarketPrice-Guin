
import pytest
import json
from app import create_app, db
from app.models import User, Produit, Marche, PriceEntry

@pytest.fixture
def client():
    app = create_app()
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": False
    })

    with app.app_context():
        db.create_all()
        # Setup initial data
        p = Produit(nom="Riz Test", categorie="Cereal", unite="kg")
        m = Marche(nom="Marche Test", ville="Ville Test", region="Region Test")
        db.session.add(p)
        db.session.add(m)
        db.session.commit()
        
        yield app.test_client()
        
        db.session.remove()
        db.drop_all()

def test_auth_flow(client):
    # 1. Register
    reg_data = {
        "username": "api_user",
        "email": "api@test.com",
        "password": "password123"
    }
    rv = client.post('/api/auth/register', json=reg_data)
    assert rv.status_code == 201
    assert rv.json['success'] == True

    # 2. Login
    login_data = {
        "username": "api_user",
        "password": "password123"
    }
    rv = client.post('/api/auth/login', json=login_data)
    assert rv.status_code == 200
    assert rv.json['success'] == True

    # 3. Add Price (Authenticated)
    # Need to get product and market IDs first
    with client.application.app_context():
        p_id = Produit.query.first().id
        m_id = Marche.query.first().id

    price_data = {
        "produit_id": p_id,
        "marche_id": m_id,
        "prix": 5000,
        "date": "2026-01-01"
    }
    rv = client.post('/api/prix/ajouter', json=price_data)
    assert rv.status_code == 201
    assert rv.json['success'] == True
    
    # 4. Logout
    rv = client.post('/api/auth/logout')
    assert rv.status_code == 200
    
    # 5. Fail Add Price (Unauthenticated)
    rv = client.post('/api/prix/ajouter', json=price_data)
    assert rv.status_code == 401  # Unauthorized

def test_comparison_api(client):
    # Setup data
    with client.application.app_context():
        p = Produit.query.first()
        m1 = Marche.query.first()

        # Créer un deuxième marché et s'assurer que son ID est bien généré
        m2 = Marche(nom="Marche 2", ville="Ville 2", region="Region 2")
        db.session.add(m2)
        db.session.commit()  # Commit explicite pour garantir m2.id

        # Recharger les objets avec leurs IDs
        m1_id = m1.id
        m2_id = m2.id
        p_id = p.id

        # Ajouter les prix directement
        pe1 = PriceEntry(produit_id=p_id, marche_id=m1_id, prix=1000, is_validated=True)
        pe2 = PriceEntry(produit_id=p_id, marche_id=m2_id, prix=1200, is_validated=True)
        db.session.add_all([pe1, pe2])
        db.session.commit()

    # Test Comparison
    rv = client.get(f'/api/comparaison?produit_id={p_id}&marche_ids={m1_id}&marche_ids={m2_id}')
    assert rv.status_code == 200
    data = rv.json
    assert len(data) == 2
    prices = {d['marche']: d['prix'] for d in data}
    assert prices['Marche Test'] == 1000
    assert prices['Marche 2'] == 1200
