import pytest
from app import create_app, db
from app.models import User, Produit, Marche, PriceEntry

@pytest.fixture
def app():
    app = create_app()
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": False
    })

    with app.app_context():
        db.create_all()
        
        # Create test data
        user = User(username="testuser", email="test@example.com")
        user.set_password("password")
        db.session.add(user)
        
        marche = Marche(nom="Test Market", ville="Test City", region="Test Region")
        db.session.add(marche)
        
        produit = Produit(nom="Test Product", categorie="Test Category", unite="kg")
        db.session.add(produit)
        
        db.session.commit()
        
        yield app
        
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def runner(app):
    return app.test_cli_runner()
