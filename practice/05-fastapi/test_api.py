from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from main import create_app
from storage import Loan

def test_contract(tmp_path):
    app = create_app(tmp_path / "test.db")
    with TestClient(app) as c:
        url = "/books/1/loans"
        for value in [0, -1, "1", True, 4]:
            assert c.post(url, json={"count":value}).status_code == 422
        assert c.post("/books/9/loans", json={"count":1}).status_code == 404
        assert c.get("/books/1").json()["stock"] == 2
        result = c.post(url, json={"count":2})
        assert result.status_code == 201 and result.json()["stock"] == 0
        assert c.post(url, json={"count":1}).status_code == 409
        assert c.get("/books/1").json()["stock"] == 0
        with Session(app.state.engine) as db:
            assert db.scalar(select(func.count()).select_from(Loan)) == 1

def test_restart(tmp_path):
    path = tmp_path / "restart.db"
    with TestClient(create_app(path)) as c:
        assert c.post("/books/1/loans", json={"count":1}).status_code == 201
    with TestClient(create_app(path)) as c:
        assert c.get("/books/1").json()["stock"] == 1


def test_rollback(tmp_path, monkeypatch):
    import main
    import pytest
    path = tmp_path / "rollback.db"
    app = create_app(path)
    original = main.deduct

    def fail_after_update(db, book_id, count):
        assert original(db, book_id, count) == 1
        raise RuntimeError("test failure after update")

    with TestClient(app) as c:
        with monkeypatch.context() as patches:
            patches.setattr(main, "deduct", fail_after_update)
            with pytest.raises(RuntimeError, match="after update"):
                c.post("/books/1/loans", json={"count":1})
        assert c.get("/books/1").json()["stock"] == 2
        with Session(app.state.engine) as db:
            assert db.scalar(select(func.count()).select_from(Loan)) == 0
        assert c.post("/books/1/loans", json={"count":1}).status_code == 201
