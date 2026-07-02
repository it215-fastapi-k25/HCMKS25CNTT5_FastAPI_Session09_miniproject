"""
test_main.py
Bộ test kiểm thử tự động bằng TestClient - chạy trước khi commit/PR
để đảm bảo API hoạt động đúng SRS và các Edge Cases ở mục 6 SRS.
"""

import database
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def setup_function():
    """Reset database trước mỗi test để các test độc lập với nhau."""
    database.tasks_db.clear()
    database._next_id_counter = 1


# ---------------- POST /tasks (Quốc Thịnh) ----------------
def test_create_task_success():
    res = client.post("/tasks", json={
        "title": "Thiết kế cơ sở dữ liệu Shop AI",
        "description": "Xây dựng bảng và stored procedure",
        "assignee": "QuyDev",
        "priority": 1,
    })
    assert res.status_code == 201
    body = res.json()
    assert body["data"]["status"] == "todo"
    assert body["data"]["id"] == 1


def test_create_task_duplicate_title():
    client.post("/tasks", json={"title": "Task A", "description": "d", "assignee": "AB", "priority": 2})
    res = client.post("/tasks", json={"title": "Task A", "description": "d2", "assignee": "CD", "priority": 3})
    assert res.status_code == 400
    assert res.json()["error"].startswith("ERR-TASK-01")


def test_create_task_priority_out_of_range():
    res = client.post("/tasks", json={"title": "Task B", "description": "d", "assignee": "AB", "priority": 6})
    assert res.status_code == 422


def test_create_task_missing_field():
    res = client.post("/tasks", json={"title": "Task C", "priority": 2})
    assert res.status_code == 422


# ---------------- GET /tasks/{task_id} (Quốc Anh) ----------------
def test_get_task_detail_success():
    create_res = client.post("/tasks", json={"title": "Task D", "description": "d", "assignee": "AB", "priority": 2})
    task_id = create_res.json()["data"]["id"]
    res = client.get(f"/tasks/{task_id}")
    assert res.status_code == 200
    assert "internal_notes" not in res.json()["data"]  # đảm bảo bảo mật DTO


def test_get_task_detail_not_found():
    res = client.get("/tasks/999")
    assert res.status_code == 404


def test_get_task_detail_invalid_id_type():
    res = client.get("/tasks/abc")
    assert res.status_code == 422


# ---------------- PUT /tasks/{task_id} (Tấn Du) ----------------
def test_update_task_success():
    create_res = client.post("/tasks", json={"title": "Task E", "description": "d", "assignee": "AB", "priority": 2})
    task_id = create_res.json()["data"]["id"]
    res = client.put(f"/tasks/{task_id}", json={
        "title": "Task E updated", "description": "d2", "assignee": "CD", "priority": 3, "status": "in_progress",
    })
    assert res.status_code == 200
    assert res.json()["data"]["status"] == "in_progress"


def test_update_task_invalid_status():
    create_res = client.post("/tasks", json={"title": "Task F", "description": "d", "assignee": "AB", "priority": 2})
    task_id = create_res.json()["data"]["id"]
    res = client.put(f"/tasks/{task_id}", json={
        "title": "Task F", "description": "d", "assignee": "AB", "priority": 2, "status": "waiting",
    })
    assert res.status_code == 422  # Enum không hợp lệ -> chặn ở tầng Pydantic


def test_update_task_not_found():
    res = client.put("/tasks/999", json={
        "title": "Task X", "description": "d", "assignee": "AB", "priority": 2, "status": "todo",
    })
    assert res.status_code == 404


# ---------------- DELETE /tasks/{task_id} (Minh Anh) ----------------
def test_delete_task_success():
    create_res = client.post("/tasks", json={"title": "Task G", "description": "d", "assignee": "AB", "priority": 2})
    task_id = create_res.json()["data"]["id"]
    res = client.delete(f"/tasks/{task_id}")
    assert res.status_code == 204
    assert client.get(f"/tasks/{task_id}").status_code == 404


def test_delete_task_not_found():
    res = client.delete("/tasks/999")
    assert res.status_code == 404


# ---------------- GET /tasks/search (Cao Nguyên) ----------------
def test_search_task_by_keyword():
    client.post("/tasks", json={"title": "Design UI Login", "description": "d", "assignee": "Nguyen", "priority": 2})
    client.post("/tasks", json={"title": "Backend Auth", "description": "d", "assignee": "Tung", "priority": 3})
    res = client.get("/tasks/search", params={"keyword": "login"})
    assert res.status_code == 200
    assert res.json()["data"]["total"] == 1


def test_search_task_empty_result():
    res = client.get("/tasks/search", params={"keyword": "khong_ton_tai"})
    assert res.status_code == 200
    assert res.json()["data"]["total"] == 0
    assert res.json()["data"]["data"] == []


def test_search_task_by_status():
    create_res = client.post("/tasks", json={"title": "Task H", "description": "d", "assignee": "AB", "priority": 2})
    task_id = create_res.json()["data"]["id"]
    client.put(f"/tasks/{task_id}", json={
        "title": "Task H", "description": "d", "assignee": "AB", "priority": 2, "status": "done",
    })
    res = client.get("/tasks/search", params={"status": "done"})
    assert res.status_code == 200
    assert res.json()["data"]["total"] == 1
