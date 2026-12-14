import os
import tempfile

fd, path = tempfile.mkstemp(suffix=".db")
os.close(fd)
os.environ["DB_PATH"] = path

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_pantry_flow():
    assert client.get("/health").json() == {"status": "ok"}
    result = client.post("/items", json={"name": "Milk", "quantity": 1, "unit": "cartons", "daily_use": 0.2})
    assert result.status_code == 201
    assert client.get("/items").json()[0]["name"] == "Milk"
    suggestions = client.get("/recommendations?days_ahead=5").json()["suggestions"]
    assert any(s["item"] == "Milk" for s in suggestions)
    assert client.post("/items/Milk/use", json={"quantity": 0.5}).json()["remaining"] == 0.5
    assert client.delete("/items/Milk").status_code == 200
