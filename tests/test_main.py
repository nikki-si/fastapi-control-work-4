from fastapi.testclient import TestClient
from app.main import app, _users_db

client = TestClient(app)

def setup_function():
    """Очистка in-memory хранилища перед каждым тестом"""
    _users_db.clear()

def test_create_user_success():
    resp = client.post("/users", json={
        "username": "john_doe",
        "age": 25,
        "email": "john@example.com",
        "password": "secret123",
        "phone": "+1234567890"
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["username"] == "john_doe"
    assert isinstance(data["id"], int)
    assert data["id"] > 0

def test_create_user_duplicate_username():
    client.post("/users", json={
        "username": "duplicate",
        "age": 22,
        "email": "dup@example.com",
        "password": "password123"
    })
    resp = client.post("/users", json={
        "username": "duplicate",
        "age": 30,
        "email": "another@example.com",
        "password": "password123"
    })
    assert resp.status_code == 400
    assert "Username already exists" in resp.json()["detail"]

def test_get_user_not_found():
    resp = client.get("/users/999")
    assert resp.status_code == 404
    assert "User not found" in resp.json()["detail"]

def test_get_user_success():
    create_resp = client.post("/users", json={
        "username": "alice",
        "age": 28,
        "email": "alice@example.com",
        "password": "qwerty1234"
    })
    assert create_resp.status_code == 201
    user_id = create_resp.json()["id"]
    
    # Получаем пользователя по его реальному ID
    resp = client.get(f"/users/{user_id}")
    assert resp.status_code == 200
    assert resp.json()["username"] == "alice"

def test_delete_user_success():
    create_resp = client.post("/users", json={
        "username": "bob",
        "age": 35,
        "email": "bob@example.com",
        "password": "bobsecret"
    })
    assert create_resp.status_code == 201
    user_id = create_resp.json()["id"]
    
    resp = client.delete(f"/users/{user_id}")
    assert resp.status_code == 204

def test_delete_user_twice():
    client.post("/users", json={
        "username": "charlie",
        "age": 40,
        "email": "charlie@example.com",
        "password": "charliepass"
    })
    client.delete("/users/1")
    resp = client.delete("/users/1")
    assert resp.status_code == 404

def test_validation_error():
    resp = client.post("/users", json={
        "username": "u",
        "age": 15,
        "email": "not_an_email",
        "password": "short"
    })
    assert resp.status_code == 422
    assert "Validation error" in resp.json()["detail"]

