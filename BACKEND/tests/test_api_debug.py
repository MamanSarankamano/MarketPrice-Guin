
import pytest
from app import create_app, db
from app.models import Produit, Marche, PriceEntry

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
        
        # Add price entry
        pe = PriceEntry(produit_id=p.id, marche_id=m.id, prix=1000, is_validated=True)
        db.session.add(pe)
        db.session.commit()
        
        yield app.test_client()
        
        db.session.remove()
        db.drop_all()

def test_api_prix_500(client):
    rv = client.get('/api/prix')
    print(rv.data)
    assert rv.status_code == 200
