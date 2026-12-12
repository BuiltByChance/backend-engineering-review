import pytest
from app import create_app, validate_count

@pytest.fixture
def client():
    app = create_app()
    app.config.update(TESTING=True)
    return app.test_client()

@pytest.mark.parametrize("value,allowed", [
    (0, False), (True, False), ("1", False),
    (1, True), (3, True), (4, False)
])
def test_range(value, allowed):
    assert validate_count(value) is allowed

def test_loan(client):
    assert client.get("/books/1").json["stock"] == 2
    assert client.post("/books/1/loans", json={"count": 2}).status_code == 201
    assert client.post("/books/1/loans", json={"count": 1}).status_code == 409
    assert client.get("/books/1").json["stock"] == 0

def test_invalid(client):
    path = "/books/1/loans"
    assert client.post(path, data="1").status_code == 415
    assert client.post(path, json={"count": True}).status_code == 400
    assert client.post(path, json=[]).status_code == 400
    assert client.get("/books/99").status_code == 404
    assert client.get("/books/1").json["stock"] == 2
