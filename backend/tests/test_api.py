import pytest
import json
from backend.app import app, init_db

@pytest.fixture(scope="module")
def client():
    # Use testing config
    app.config['TESTING'] = True

    # Initialize the database for testing
    init_db()

    with app.test_client() as client:
        yield client

def test_home_route(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b"Welcome to EasyFood API!" in response.data

def test_get_restaurants(client):
    response = client.get('/api/restaurants')
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)
    assert len(data) > 0
    assert 'name' in data[0]

def test_get_restaurant_menu(client):
    response = client.get('/api/restaurants/1/menu')
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)
    if data:
        assert 'name' in data[0]
        assert 'price' in data[0]

def test_create_order(client):
    order_data = {
        "customer_name": "Test User",
        "customer_phone": "1234567890",
        "customer_address": "123 Test Street",
        "total_amount": 25.0,
        "items": [
            {"food_item_id": 1, "quantity": 1, "price": 12.99},
            {"food_item_id": 2, "quantity": 1, "price": 12.01}
        ]
    }
    response = client.post('/api/orders', json=order_data)
    assert response.status_code == 200
    data = response.get_json()
    assert data['success'] is True
    assert 'order_id' in data

def test_get_order(client):
    # First create an order
    order_data = {
        "customer_name": "Test User 2",
        "customer_phone": "9876543210",
        "customer_address": "456 Test Avenue",
        "total_amount": 10.0,
        "items": [
            {"food_item_id": 1, "quantity": 1, "price": 10.0}
        ]
    }
    post_resp = client.post('/api/orders', json=order_data)
    order_id = post_resp.get_json()['order_id']

    response = client.get(f'/api/orders/{order_id}')
    assert response.status_code == 200
    data = response.get_json()
    assert data['id'] == order_id
    assert data['customer_name'] == "Test User 2"

def test_search_food(client):
    response = client.get('/api/search?q=Pizza')
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)
    for item in data:
        assert 'name' in item
        assert 'restaurant_name' in item
