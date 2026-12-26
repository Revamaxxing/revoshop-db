import pytest

from app import create_app
from app.extensions import db
from config import TestConfig


@pytest.fixture
def client():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
    yield app.test_client()
    with app.app_context():
        db.drop_all()


@pytest.fixture
def category_id(client):
    response = client.post("/categories", json={"category_name": "Books"})
    return response.get_json()["category_id"]


# GET all
def test_list_categories(client, category_id):
    response = client.get("/categories")
    assert response.status_code == 200
    assert response.get_json()[0]["category_name"] == "Books"


def test_list_categories_wrong_method(client):
    response = client.delete("/categories")
    assert response.status_code == 405
    assert response.get_json()["error"] == "Method not allowed"


# GET by id
def test_get_category(client, category_id):
    response = client.get(f"/categories/{category_id}")
    assert response.status_code == 200
    assert response.get_json()["products"] == []


def test_get_category_not_found(client):
    response = client.get("/categories/999")
    assert response.status_code == 404
    assert response.get_json()["error"] == "Category not found"


# POST
def test_create_category(client):
    response = client.post("/categories", json={"category_name": "Toys"})
    assert response.status_code == 201
    assert response.get_json()["category_name"] == "Toys"


def test_create_category_empty_body(client):
    response = client.post("/categories", json={})
    assert response.status_code == 400
    assert "JSON object" in response.get_json()["error"]


def test_create_category_duplicate(client, category_id):
    response = client.post("/categories", json={"category_name": "Books"})
    assert response.status_code == 400
    assert response.get_json()["error"] == "category_name already exists"


# PUT
def test_update_category(client, category_id):
    response = client.put(f"/categories/{category_id}", json={"description": "Novels"})
    assert response.status_code == 200
    assert response.get_json()["description"] == "Novels"


def test_update_category_not_found(client):
    response = client.put("/categories/999", json={"description": "Novels"})
    assert response.status_code == 404
    assert response.get_json()["error"] == "Category not found"


def test_update_category_empty_name(client, category_id):
    response = client.put(f"/categories/{category_id}", json={"category_name": ""})
    assert response.status_code == 400
    assert response.get_json()["error"] == "category_name is required"


# DELETE
def test_delete_category(client, category_id):
    response = client.delete(f"/categories/{category_id}")
    assert response.status_code == 200
    assert response.get_json()["message"] == "Category deleted"


def test_delete_category_not_found(client):
    response = client.delete("/categories/999")
    assert response.status_code == 404
    assert response.get_json()["error"] == "Category not found"


def test_delete_category_with_products(client, category_id):
    client.post(
        "/products",
        json={"product_name": "Novel", "price": 10, "category_id": category_id},
    )
    response = client.delete(f"/categories/{category_id}")
    assert response.status_code == 409
    assert response.get_json()["error"] == "Category still has products"