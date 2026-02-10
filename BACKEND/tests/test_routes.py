def test_index_page(client):
    """Test that the index page loads correctly"""
    response = client.get('/')
    assert response.status_code == 200
    assert b"MarketPrice" in response.data

def test_login_page(client):
    """Test that the login page loads"""
    response = client.get('/auth/login')
    assert response.status_code == 200
    assert b"Connexion" in response.data

def test_dashboard_redirect(client):
    """Test that accessing dashboard without login redirects"""
    response = client.get('/dashboard')
    assert response.status_code == 302
    # Location est une chaîne de caractères, pas des bytes
    assert "/auth/login" in response.headers.get("Location", "")

def test_prices_page(client):
    """Test that prices page loads"""
    response = client.get('/prix')
    assert response.status_code == 200
