import time
import pytest
from app import create_app, db
from app.models import Produit, Marche, PriceEntry, User
from datetime import datetime, timedelta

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
        # Seed data
        u = User(username='test', email='test@test.com')
        u.set_password('password')
        db.session.add(u)
        
        p1 = Produit(nom="Riz", categorie="Cereal", unite="kg")
        p2 = Produit(nom="Huile", categorie="Huile", unite="L")
        m1 = Marche(nom="Madina", ville="Conakry", region="Conakry")
        m2 = Marche(nom="Kenien", ville="Conakry", region="Conakry")
        db.session.add_all([u, p1, p2, m1, m2])
        db.session.commit()
        
        # Add a significant number of entries to make benchmarks measurable
        entries = []
        base_date = datetime.now()
        for i in range(200):
            pe1 = PriceEntry(produit_id=p1.id, marche_id=m1.id, prix=1000+i, date=base_date - timedelta(days=i), is_validated=True)
            pe2 = PriceEntry(produit_id=p2.id, marche_id=m2.id, prix=5000+i, date=base_date - timedelta(days=i), is_validated=True)
            entries.extend([pe1, pe2])
        
        db.session.add_all(entries)
        db.session.commit()
        
        yield app.test_client()
        
        db.session.remove()
        db.drop_all()

def test_benchmark_stats(client):
    start = time.time()
    rv = client.get('/api/statistiques')
    end = time.time()
    print(f"\n[BENCHMARK] Stats API Time: {end - start:.4f}s")
    assert rv.status_code == 200

def test_benchmark_comparaison(client):
    # Comparaison de plusieurs marchés
    start = time.time()
    rv = client.get('/comparaison?produit_id=1&marche_ids=1&marche_ids=2')
    end = time.time()
    print(f"\n[BENCHMARK] Comparaison Page Time: {end - start:.4f}s")
    assert rv.status_code == 200

def test_benchmark_predictions(client):
    start = time.time()
    rv = client.get('/prediction?produit_id=1&marche_id=1')
    end = time.time()
    print(f"\n[BENCHMARK] Prediction Page Time: {end - start:.4f}s")
    assert rv.status_code == 200
