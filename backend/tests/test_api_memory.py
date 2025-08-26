import pytest
from backend.app import app, init_db

# Fixture for creating a test client with in-memory DB
@pytest.fixture
def test_client():
    # Override DB_PATH for tests
    app.config['DB_PATH'] = ":memory:"
    
    # Initialize in-memory database
    init_db()
    
    # Flask test client
    with app.test_client() as client:
        yield client

# -----------------------------
# Test functions
# -----------------------------
def test_home_route(test_client):
    response = test_client.get('/')
    assert response.status_code == 200
    assert b"Welcome to EasyFood API!" in response.data

def test_get_restaurants(test_client):
    response = test_client.get('/api/restaurants')
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)
    assert len(data) > 0  # Sample restaurants inserted

def test_get_restaurant_menu(test_client):
    response = test_client.get('/api/restaurants/1/menu')
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)
    assert len(data) > 0  # Sample food items inserted
