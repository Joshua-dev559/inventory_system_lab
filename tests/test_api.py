
import pytest
from app.main import app
import app.external_api as external_api

@pytest.fixture
def client():
       app.config['TESTING'] = True
       with app.test_client() as client:
           yield client

def test_get_inventory_empty(client):
       response = client.get('/inventory')
       assert response.status_code == 200
       assert response.get_json() == []

def test_add_item(client):
       response = client.post('/inventory', json={"name": "Test Item", "barcode": "12345", "quantity": 10, "price": 1.5})
       assert response.status_code == 201
       data = response.get_json()
       assert data['name'] == "Test Item"
       assert data['id'] == 1

def test_get_item(client):
       client.post('/inventory', json={"name": "Test Item", "barcode": "12345", "quantity": 10, "price": 1.5})
       response = client.get('/inventory/1')
       assert response.status_code == 200
       assert response.get_json()['name'] == "Test Item"

def test_update_item(client):
       client.post('/inventory', json={"name": "Test Item", "barcode": "12345", "quantity": 10, "price": 1.5})
       response = client.patch('/inventory/1', json={"quantity": 20})
       assert response.status_code == 200
       assert response.get_json()['quantity'] == 20

def test_delete_item(client):
       client.post('/inventory', json={"name": "Test Item", "barcode": "12345", "quantity": 10, "price": 1.5})
       response = client.delete('/inventory/1')
       assert response.status_code == 200
       assert client.get('/inventory/1').status_code == 404

def test_fetch_product_data_uses_headers(monkeypatch):
       captured = {}

       class DummyResponse:
           status_code = 200
           def json(self):
               return {"status": 1, "product": {"product_name": "Test Product",
                       "brands": "Test Brand", "categories": "Test Category"}}

       def fake_get(url, timeout=10, headers=None):
           captured["url"] = url
           captured["timeout"] = timeout
           captured["headers"] = headers
           return DummyResponse()

       monkeypatch.setattr(external_api.requests, "get", fake_get)
       result = external_api.fetch_product_data("12345")

       assert result["name"] == "Test Product"
       assert captured["headers"]["User-Agent"] == "Mozilla/5.0"
       assert captured["timeout"] == 10