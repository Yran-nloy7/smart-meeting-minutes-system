import os

os.environ["ASR_ENGINE"] = "mock"
os.environ["DATABASE_URL"] = "sqlite:///./data/test_meeting.db"

from fastapi.testclient import TestClient

from app.main import app


def test_todo_flow():
    with TestClient(app) as client:
        created = client.post("/api/todos", json={"title": "整理开题材料", "due_at": "2026-12-31T18:00:00"})
        assert created.status_code == 200
        todo_id = created.json()["id"]
        assert created.json()["done"] is False
        assert created.json()["due_at"] is not None

        listed = client.get("/api/todos")
        assert any(item["id"] == todo_id for item in listed.json())

        updated = client.patch(f"/api/todos/{todo_id}", json={"done": True, "title": "整理开题材料并打印"})
        assert updated.status_code == 200
        assert updated.json()["done"] is True
        assert updated.json()["title"] == "整理开题材料并打印"

        deleted = client.delete(f"/api/todos/{todo_id}")
        assert deleted.status_code == 200
        missing = client.patch(f"/api/todos/{todo_id}", json={"done": False})
        assert missing.status_code == 404
