import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app, _users_db
from faker import Faker

fake = Faker()

@pytest.fixture
def non_existing_id():
    return 99999

@pytest.fixture(autouse=True)
async def clear_db():
    """Очистка перед каждым тестом"""
    _users_db.clear()
    yield

@pytest.mark.asyncio
async def test_create_user_async():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        user_data = {
            "username": fake.user_name(),
            "age": fake.random_int(min=19, max=80),
            "email": fake.email(),
            "password": fake.password(length=10),
            "phone": fake.phone_number()
        }
        resp = await ac.post("/users", json=user_data)
        assert resp.status_code == 201
        json_resp = resp.json()
        assert json_resp["username"] == user_data["username"]
        assert json_resp["id"] == 1

@pytest.mark.asyncio
async def test_get_user_async():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        create_resp = await ac.post("/users", json={
            "username": "temp_user",
            "age": 30,
            "email": "temp@example.com",
            "password": "temppass12",
            "phone": "+123456789"
        })
        user_id = create_resp.json()["id"]
        get_resp = await ac.get(f"/users/{user_id}")
        assert get_resp.status_code == 200
        assert get_resp.json()["username"] == "temp_user"

@pytest.mark.asyncio
async def test_get_nonexistent_user_async(non_existing_id):
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        resp = await ac.get(f"/users/{non_existing_id}")
        assert resp.status_code == 404
        assert "User not found" in resp.json()["detail"]

@pytest.mark.asyncio
async def test_delete_user_async():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        create_resp = await ac.post("/users", json={
            "username": "delete_me",
            "age": 25,
            "email": "del@example.com",
            "password": "deletepass99",
        })
        user_id = create_resp.json()["id"]
        del_resp = await ac.delete(f"/users/{user_id}")
        assert del_resp.status_code == 204
        del_again = await ac.delete(f"/users/{user_id}")
        assert del_again.status_code == 404

@pytest.mark.asyncio
async def test_validation_async():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        resp = await ac.post("/users", json={"username": "no", "age": 10})
        assert resp.status_code == 422
