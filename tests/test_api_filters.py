
import pytest
from datetime import datetime, timedelta, UTC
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
        
        # Setup data
        p1 = Produit(nom="Riz", categorie="Cereal", unite="kg")
        p2 = Produit(nom="Huile", categorie="Oil", unite="L")
        m1 = Marche(nom="Marche A", ville="Ville A", region="Region A")
        m2 = Marche(nom="Marche B", ville="Ville B", region="Region B")
        
        db.session.add_all([p1, p2, m1, m2])
        db.session.commit()
        
        # Add prices
        # Riz at Marche A (Recent)
        today = datetime.now(UTC).date()
        pe1 = PriceEntry(produit_id=p1.id, marche_id=m1.id, prix=5000, date=today, is_validated=True)
        # Riz at Marche A (Old)
        pe2 = PriceEntry(produit_id=p1.id, marche_id=m1.id, prix=4800, date=today - timedelta(days=10), is_validated=True)
        # Huile at Marche B
        pe3 = PriceEntry(produit_id=p2.id, marche_id=m2.id, prix=10000, date=today, is_validated=True)
        
        db.session.add_all([pe1, pe2, pe3])
        db.session.commit()
        
        yield app.test_client()
        
        db.session.remove()
        db.drop_all()

def test_filter_by_produit(client):
    # Get product ID for Riz
    with client.application.app_context():
        p_id = Produit.query.filter_by(nom="Riz").first().id
        
    rv = client.get(f'/api/prix?produit_id={p_id}')
    assert rv.status_code == 200
    data = rv.json
    assert len(data) == 2
    assert all(d['produit'] == "Riz" for d in data)

def test_filter_by_marche(client):
    with client.application.app_context():
        m_id = Marche.query.filter_by(nom="Marche B").first().id
        
    rv = client.get(f'/api/prix?marche_id={m_id}')
    assert rv.status_code == 200
    data = rv.json
    assert len(data) == 1
    assert data[0]['marche'] == "Marche B"
    assert data[0]['produit'] == "Huile"

def test_filter_by_date(client):
    # Filter for last 5 days
    date_debut = (datetime.now(UTC) - timedelta(days=5)).strftime('%Y-%m-%d')
    
    rv = client.get(f'/api/prix?date_debut={date_debut}')
    assert rv.status_code == 200
    data = rv.json
    # Should exclude the old entry (10 days ago)
    assert len(data) == 2
    
