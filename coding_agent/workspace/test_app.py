import pytest
from fastapi.testclient import TestClient
import app as app_module
from app import app

client = TestClient(app)

@pytest.fixture(autouse=True)
def reset_db():
    app_module.init_db()
    conn = app_module.get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM todos")
    cursor.execute("DELETE FROM sqlite_sequence WHERE name='todos'")
    conn.commit()
    conn.close()

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Todo List" in response.text

def test_create_todo():
    response = client.post("/todos", json={"title": "Buy groceries", "description": "Milk, Eggs, Bread", "completed": False})
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Buy groceries"
    assert data["description"] == "Milk, Eggs, Bread"
    assert data["completed"] is False

def test_list_todos():
    client.post("/todos", json={"title": "Task 1"})
    client.post("/todos", json={"title": "Task 2"})
    response = client.get("/todos")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["title"] == "Task 1"
    assert data[1]["title"] == "Task 2"

def test_get_todo_by_id():
    client.post("/todos", json={"title": "Single Task"})
    response = client.get("/todos/1")
    assert response.status_code == 200
    assert response.json()["title"] == "Single Task"

    response = client.get("/todos/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Todo not found"

def test_update_todo():
    client.post("/todos", json={"title": "Initial Task", "completed": False})
    response = client.put("/todos/1", json={"title": "Updated Task", "completed": True})
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Task"
    assert data["completed"] is True

    response = client.put("/todos/999", json={"title": "Non-existent"})
    assert response.status_code == 404

def test_toggle_todo_completed():
    # Create todo with completed=False by default
    create_res = client.post("/todos", json={"title": "Toggle test item"})
    assert create_res.status_code == 201
    assert create_res.json()["completed"] is False

    # Toggle to True via PATCH
    response = client.patch("/todos/1/toggle")
    assert response.status_code == 200
    assert response.json()["completed"] is True

    # Toggle back to False via POST alias
    response = client.post("/todos/1/toggle")
    assert response.status_code == 200
    assert response.json()["completed"] is False

    # Toggle non-existent todo returns 404
    response = client.patch("/todos/999/toggle")
    assert response.status_code == 404

def test_delete_todo():
    client.post("/todos", json={"title": "To be deleted"})
    response = client.delete("/todos/1")
    assert response.status_code == 204

    response = client.get("/todos/1")
    assert response.status_code == 404

    response = client.delete("/todos/999")
    assert response.status_code == 404
