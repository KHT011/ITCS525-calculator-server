from fastapi.testclient import TestClient
from main import app, history, HISTORY_MAX  # or whatever your app module is

client = TestClient(app)

def test_basic_division():
    r = client.post("/calculate", params={"expr": "30/4"})
    assert r.status_code == 200
    data = r.json()
    assert data["ok"] is True
    assert abs(data["result"] - 7.5) < 1e-9

def test_percent_subtraction():
    r = client.post("/calculate", params={"expr": "100 - 6%"})
    assert r.status_code == 200
    data = r.json()
    assert data["ok"] is True
    assert abs(data["result"] - 94.0) < 1e-9

def test_standalone_percent():
    r = client.post("/calculate", params={"expr": "6%"})
    assert r.status_code == 200
    data = r.json()
    assert data["ok"] is True
    assert abs(data["result"] - 0.06) < 1e-9

def test_invalid_expr_returns_ok_false():
    r = client.post("/calculate", params={"expr": "2**(3"})
    assert r.status_code == 200
    data = r.json()
    assert data["ok"] is False
    assert "error" in data and data["error"] != ""


# TODO Add more tests


# ---------- Tests for GET /history ----------
def test_get_history_default_limit():
    # prepare history
    history.clear()
    history.extend([{"op": "add", "a": 1, "b": 2, "result": 3} for _ in range(5)])

    response = client.get("/history")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 5  # default limit = 50 > 5, so returns all


def test_get_history_with_limit():
    history.clear()
    history.extend([{"op": "add", "a": i, "b": i, "result": i + i} for i in range(10)])

    response = client.get("/history?limit=3")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    # should return last 3 entries
    assert data[-1]["a"] == 9


def test_get_history_invalid_limit():
    response = client.get(f"/history?limit={HISTORY_MAX + 1}")
    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is False
    assert "Limit must be between" in data["error"]


# ---------- Tests for DELETE /history ----------
def test_clear_history_success():
    history.clear()
    history.extend([{"op": "add", "a": 1, "b": 2, "result": 3} for _ in range(5)])

    response = client.delete("/history")
    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["cleared"] is True
    assert len(history) == 0  # should be cleared


def test_clear_history_when_empty():
    history.clear()

    response = client.delete("/history")
    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["cleared"] is True
    assert len(history) == 0


def test_clear_history_and_check_get():
    history.clear()
    history.extend([{"op": "sub", "a": 10, "b": 5, "result": 5}])

    # clear
    client.delete("/history")
    # now get should return empty list
    response = client.get("/history")
    data = response.json()
    assert data == []
